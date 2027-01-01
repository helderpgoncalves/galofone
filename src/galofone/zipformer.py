"""The network of Pintainho: TinyASR's Zipformer2 transducer, for whole batches.

Adapted from the PyTorch port in tinyasr.blood (Copyright 2026 Mahimai Raja J, Apache License 2.0), itself a port of TinyASR
(Apache License 2.0). Changed here: it takes batches, computes the sound features on the GPU, and can be trained. Weight names are
those of TinyASR, so its files load as they are and trained weights go back to its engine.

There are no masks: every utterance of a batch is filled with quiet up to the same length, which is also what a microphone hears
when somebody stops talking.
"""

import math

import torch
import torch.nn.functional as F
from torch import nn

DIMS, LAYERS, SLOWER = (192, 256, 384, 512, 384, 256), (2, 2, 3, 3, 3, 2), (1, 2, 4, 8, 4, 2)
HIDDEN, HEADS, KERNEL = (512, 768, 1024, 1536, 1024, 768), (4, 4, 4, 8, 4, 4), (31, 31, 15, 15, 15, 31)
QUERY, VALUE, PLACE, PLACES = 32, 12, 4, 48
VOCABULARY, SHARED, OWN, LANGUAGES = 4128, 32, 1024, ("en", "es", "it", "pt")
PT = LANGUAGES.index("pt")
ALLOWED = [*range(SHARED), *range(SHARED + PT * OWN, SHARED + (PT + 1) * OWN)]  # what Portuguese may write; blank is first
AT_ONCE = 2**29  # scores of the loss worked out together


def swoosh(x, shift, c):
    return F.softplus(x - shift) - 0.08 * x - c


def swoosh_l(x):
    return swoosh(x, 4.0, 0.035)


def swoosh_r(x):
    return swoosh(x, 1.0, 0.3132617)


class Sound(nn.Module):
    """Batch x samples to batch x frames x 80: Kaldi filterbank of 25 ms every 10 ms, as TinyASR computes it."""

    def __init__(self):
        super().__init__()
        i = torch.arange(400, dtype=torch.float64)
        mel = lambda f: 1127 * torch.log(1 + f / 700)
        ends = mel(torch.tensor([20.0, 7600.0], dtype=torch.float64))
        edge = torch.linspace(ends[0], ends[1], 82, dtype=torch.float64)
        m = mel(torch.arange(256, dtype=torch.float64) * 16000 / 512)
        left, mid, right = edge[:-2, None], edge[1:-1, None], edge[2:, None]
        banks = torch.minimum((m - left) / (mid - left), (right - m) / (right - mid)).clamp(min=0)
        self.register_buffer("window", ((0.5 - 0.5 * torch.cos(2 * math.pi * i / 399)) ** 0.85).float(), persistent=False)
        self.register_buffer("banks", banks.float().T, persistent=False)

    def forward(self, x):
        n = x.shape[1]
        s = torch.arange((n + 80) // 160, device=x.device)[:, None] * 160 - 120 + torch.arange(400, device=x.device)
        s = torch.where(s < 0, -s - 1, s)
        w = x[:, torch.where(s >= n, 2 * n - 1 - s, s)]
        w = w - w.mean(-1, keepdim=True)
        w = torch.cat([0.03 * w[..., :1], w[..., 1:] - 0.97 * w[..., :-1]], -1) * self.window
        power = torch.fft.rfft(w, 512)[..., :256].abs() ** 2
        return torch.log((power @ self.banks).clamp(min=torch.finfo(torch.float32).eps))


class Norm(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.bias, self.log_scale = nn.Parameter(torch.zeros(dim)), nn.Parameter(torch.zeros(()))

    def forward(self, x):
        return x * (self.log_scale.exp() / ((x - self.bias) ** 2).mean(-1, keepdim=True).sqrt())


class Bypass(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.bypass_scale = nn.Parameter(torch.ones(dim))

    def forward(self, before, x):
        return before + (x - before) * self.bypass_scale


class Forward(nn.Module):
    def __init__(self, dim, hidden):
        super().__init__()
        self.in_proj, self.out_proj = nn.Linear(dim, hidden), nn.Linear(hidden, dim)

    def forward(self, x):
        return self.out_proj(swoosh_l(self.in_proj(x)))


def places(t, device):
    v = torch.arange(1 - t, t, device=device, dtype=torch.float32)
    c = math.sqrt(PLACES)
    a = torch.atan(c * v.sign() * ((v.abs() + c).log() - math.log(c)) / (PLACES / (2 * math.pi)))
    a = a[:, None] * torch.arange(1, PLACES // 2 + 1, device=device)
    p = torch.stack([a.cos(), a.sin()], -1).reshape(2 * t - 1, PLACES)
    p[:, -1] = 1
    return p


class Weights(nn.Module):
    def __init__(self, dim, heads):
        super().__init__()
        self.heads = heads
        self.in_proj = nn.Linear(dim, heads * (2 * QUERY + PLACE))
        self.linear_pos = nn.Linear(PLACES, heads * PLACE, bias=False)

    def forward(self, x, place):
        b, t, _ = x.shape
        h = self.heads
        q, k, p = self.in_proj(x).split([h * QUERY, h * QUERY, h * PLACE], -1)
        q, k, p = (y.reshape(b, t, h, -1).transpose(1, 2) for y in (q, k, p))
        by_place = p @ self.linear_pos(place).reshape(2 * t - 1, h, PLACE).permute(1, 2, 0)  # b x h x t x (2t - 1)
        i = torch.arange(t, device=x.device)
        by_place = by_place.gather(3, (t - 1 - i[:, None] + i).expand(b, h, t, t))
        return (q @ k.transpose(2, 3) + by_place).float().softmax(-1)


class Attention(nn.Module):
    def __init__(self, dim, heads):
        super().__init__()
        self.heads = heads
        self.in_proj, self.out_proj = nn.Linear(dim, heads * VALUE), nn.Linear(heads * VALUE, dim)

    def forward(self, x, w):
        b, t, _ = x.shape
        v = self.in_proj(x).reshape(b, t, self.heads, VALUE).transpose(1, 2)
        return self.out_proj((w.to(v.dtype) @ v).transpose(1, 2).reshape(b, t, -1))


class Gated(nn.Module):
    def __init__(self, dim, hidden):
        super().__init__()
        self.in_proj, self.out_proj = nn.Linear(dim, 3 * hidden), nn.Linear(hidden, dim)

    def forward(self, x, w):
        s, v, g = self.in_proj(x).chunk(3, -1)
        v = v * s.tanh()
        return self.out_proj((w[:, 0].to(v.dtype) @ v) * g)


class Depthwise(nn.Module):
    """What came before, plus what is around, the latter corrected at both ends of the audio."""

    def __init__(self, dim, kernel):
        super().__init__()
        self.kernel = kernel
        self.causal_conv = nn.Conv1d(dim, dim, kernel // 2 + 1, groups=dim)
        self.chunkwise_conv = nn.Conv1d(dim, dim, kernel, groups=dim)
        self.chunkwise_conv_scale = nn.Parameter(torch.zeros(2, dim, kernel))

    def forward(self, x):  # batch x dim x time
        t, k = x.shape[2], self.kernel
        n = min(t, k)
        first, last = self.chunkwise_conv_scale
        ends = 1 + F.pad(first[:, :n], (0, t - n)) + F.pad(last[:, k - n :], (t - n, 0))
        return self.causal_conv(F.pad(x, (k // 2, 0))) + self.chunkwise_conv(F.pad(x, (k // 2, k // 2))) * ends


class Convolution(nn.Module):
    def __init__(self, dim, kernel):
        super().__init__()
        self.in_proj, self.out_proj = nn.Linear(dim, 2 * dim), nn.Linear(dim, dim)
        self.depthwise_conv = Depthwise(dim, kernel)

    def forward(self, x):
        return self.out_proj(swoosh_r(self.depthwise_conv(F.glu(self.in_proj(x), -1).transpose(1, 2)).transpose(1, 2)))


class Layer(nn.Module):
    def __init__(self, dim, hidden, heads, kernel):
        super().__init__()
        self.self_attn_weights = Weights(dim, heads)
        self.feed_forward1 = Forward(dim, hidden * 3 // 4)
        self.feed_forward2 = Forward(dim, hidden)
        self.feed_forward3 = Forward(dim, hidden * 5 // 4)
        self.nonlin_attention = Gated(dim, 3 * dim // 4)
        self.self_attn1, self.self_attn2 = Attention(dim, heads), Attention(dim, heads)
        self.conv_module1, self.conv_module2 = Convolution(dim, kernel), Convolution(dim, kernel)
        self.norm, self.bypass, self.bypass_mid = Norm(dim), Bypass(dim), Bypass(dim)
        self.bypass_scale = nn.Parameter(torch.ones(dim), requires_grad=False)  # in the files, not used

    def forward(self, x, place):
        before, w = x, self.self_attn_weights(x, place)
        x = x + self.feed_forward1(x)
        x = x + self.nonlin_attention(x, w)
        x = x + self.self_attn1(x, w)
        x = x + self.conv_module1(x)
        x = x + self.feed_forward2(x)
        x = self.bypass_mid(before, x)
        x = x + self.self_attn2(x, w)
        x = x + self.conv_module2(x)
        x = x + self.feed_forward3(x)
        return self.bypass(before, self.norm(x))


class Layers(nn.Module):
    def __init__(self, s):
        super().__init__()
        self.layers = nn.ModuleList(Layer(DIMS[s], HIDDEN[s], HEADS[s], KERNEL[s]) for _ in range(LAYERS[s]))

    def forward(self, x):
        place = places(x.shape[1], x.device)
        for layer in self.layers:
            x = layer(x, place)
        return x


class Fewer(nn.Module):
    """One frame out of every `n`, the last one repeated when some are missing."""

    def __init__(self, n):
        super().__init__()
        self.n, self.bias = n, nn.Parameter(torch.zeros(n))

    def forward(self, x):
        b, t, d = x.shape
        x = torch.cat([x, x[:, -1:].expand(b, -t % self.n, d)], 1)
        return (x.reshape(b, -1, self.n, d) * self.bias.softmax(0)[:, None]).sum(2)


class Slower(nn.Module):
    def __init__(self, s):
        super().__init__()
        self.downsample, self.encoder, self.out_combiner = Fewer(SLOWER[s]), Layers(s), Bypass(DIMS[s])

    def forward(self, x):
        y = self.encoder(self.downsample(x)).repeat_interleave(self.downsample.n, 1)
        return self.out_combiner(x, y[:, : x.shape[1]])


class ConvNeXt(nn.Module):
    def __init__(self):
        super().__init__()
        self.depthwise_conv = nn.Conv2d(128, 128, 7, padding=3, groups=128)
        self.pointwise_conv1, self.pointwise_conv2 = nn.Conv2d(128, 384, 1), nn.Conv2d(384, 128, 1)

    def forward(self, x):
        return x + self.pointwise_conv2(swoosh_l(self.pointwise_conv1(self.depthwise_conv(x))))


class Entry(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv = nn.ModuleDict(
            {
                "0": nn.Conv2d(1, 8, 3, padding=(0, 1)),
                "4": nn.Conv2d(8, 32, 3, stride=2),
                "7": nn.Conv2d(32, 128, 3, stride=(1, 2)),
            }
        )
        self.convnext, self.out, self.out_norm = ConvNeXt(), nn.Linear(128 * 19, DIMS[0]), Norm(DIMS[0])

    def forward(self, x):
        x = x[:, None]
        for c in self.conv.values():
            x = swoosh_r(c(x))
        return self.out_norm(self.out(self.convnext(x).permute(0, 2, 1, 3).flatten(2)))


class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoders = nn.ModuleList(Layers(s) if SLOWER[s] == 1 else Slower(s) for s in range(len(DIMS)))
        self.downsample_output = Fewer(2)

    def forward(self, x):
        outs = []
        for d, stack in zip(DIMS, self.encoders):
            x = stack(F.pad(x, (0, d - x.shape[2])))  # a negative number cuts
            outs.append(x)
        full = outs[-1]
        for o in reversed(outs):
            full = torch.cat([full, o[..., full.shape[2] :]], -1)
        return self.downsample_output(full)


class Pintainho(nn.Module):
    def __init__(self):
        super().__init__()
        self.sound, self.encoder_embed, self.encoder = Sound(), Entry(), Encoder()
        self.lang_embed = nn.Embedding(16, DIMS[0])
        self.decoder = nn.ModuleDict(
            dict(embedding=nn.Embedding(VOCABULARY, 512), conv=nn.Conv1d(512, 512, 2, groups=128, bias=False))
        )
        self.joiner = nn.ModuleDict(
            dict(encoder_proj=nn.Linear(512, 512), decoder_proj=nn.Linear(512, 512), output_linear=nn.Linear(512, VOCABULARY))
        )
        self.register_buffer("allowed", torch.tensor(ALLOWED), persistent=False)

    def hear(self, features):
        """Batch x frames x 80 at 100 a second, to batch x frames x 512 at 25 a second."""
        return self.joiner["encoder_proj"](self.encoder(self.encoder_embed(features) + self.lang_embed.weight[PT]))

    def recall(self, last):
        """What to expect after the last two tokens. `last`: ... x 2, places in ALLOWED."""
        e = self.decoder["embedding"](self.allowed[last]).flatten(0, -3).transpose(1, 2)
        return self.joiner["decoder_proj"](self.decoder["conv"](e)[..., 0].relu()).reshape(*last.shape[:-1], 512)

    def choose(self, heard, recalled):
        out = self.joiner["output_linear"]
        return F.linear((heard + recalled).tanh(), out.weight[self.allowed], out.bias[self.allowed])

    def loss(self, features, texts):
        """Transducer loss, over the number of tokens."""
        from torchaudio.functional import rnnt_loss

        size = torch.tensor([len(t) for t in texts], dtype=torch.int32, device=features.device)
        y = torch.zeros(len(texts), max(1, int(size.max())), dtype=torch.long, device=features.device)
        for i, t in enumerate(texts):
            y[i, : len(t)] = torch.tensor(t)
        heard, recalled = self.hear(features), self.recall(F.pad(y, (2, 0)).unfold(1, 2, 1))
        with torch.autocast(features.device.type, enabled=False):
            # On the GPU torchaudio gives invalid gradients for an empty text. There the only way is to write nothing at all.
            silent = size == 0
            none = self.choose(heard[silent].float(), recalled[silent, :1].float()).log_softmax(-1)[..., 0].sum()
            # It also counts places in 32 bits, and writes outside its memory beyond them: a few at a time.
            each = heard.shape[1] * recalled.shape[1] * len(self.allowed)
            total = -none
            for i in silent.logical_not().nonzero()[:, 0].split(max(1, AT_ONCE // each)):
                if not len(i):
                    break
                u = int(size[i].max())
                p = self.choose(heard[i].float()[:, :, None], recalled[i, : u + 1].float()[:, None])
                frames = torch.full_like(size[i], heard.shape[1])
                total = total + rnnt_loss(p, y[i, :u].int(), frames, size[i], blank=0, reduction="sum")
            return total / size.sum().clamp(min=1)

    @torch.inference_mode()
    def write(self, features):
        """The likeliest token of each frame, one at most."""
        heard, n = self.hear(features).float(), len(features)
        last, out = torch.zeros(n, 2, dtype=torch.long, device=features.device), []
        recalled = self.recall(last).float()
        for t in range(heard.shape[1]):
            with torch.autocast(features.device.type, enabled=False):
                k = self.choose(heard[:, t], recalled).argmax(-1)
            last = torch.where(k[:, None] > 0, torch.stack([last[:, 1], k], 1), last)
            recalled = self.recall(last).float()
            out.append(k)
        return [[k for k in row if k] for row in torch.stack(out, 1).tolist()]


class Pieces:
    """Words to pieces and back, with the pieces TinyASR has for Portuguese."""

    def __init__(self, pieces):
        self.own = [pieces[i] for i in ALLOWED]
        self.rank = {}
        for k, p in enumerate(self.own):
            self.rank.setdefault(p, k)

    def encode(self, text):
        out = []
        for word in text.replace('"', "").split():
            w = list("▁" + word)
            while len(w) > 1:  # join the pair the vocabulary learned first
                best, i = min((self.rank.get(a + b, math.inf), i) for i, (a, b) in enumerate(zip(w, w[1:])))
                if best == math.inf:
                    break
                w[i : i + 2] = [w[i] + w[i + 1]]
            out += [self.rank.get(p, 2) for p in w]
        return out

    def decode(self, tokens):
        return "".join(self.own[k] for k in tokens if k > 2 and k != 12).replace("▁", " ").strip()  # 12: end of a turn
