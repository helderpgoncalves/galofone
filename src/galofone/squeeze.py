"""Two or three bits for each weight, learned while training.

Every sixteen rows of a matrix share a small table of values, and a weight is only the number of its place in it.
The model runs on the squeezed weights while the full ones, kept aside, receive the updates.
"""

import torch

ROWS = 16
AUXILIARY = ("alignment", "aux_ctc", "word_")  # timing heads: not needed to write text, not in the released file


def assign(x, table):
    """The place in the table nearest to each value. x: groups x values; table: groups x places, in rising order."""
    return torch.searchsorted(((table[:, 1:] + table[:, :-1]) / 2).contiguous(), x)


def fit(x, bits, table=None, rounds=30):
    """The tables that lose least (Lloyd-Max), from equal shares of the values or from the tables of before."""
    if table is None:
        at = ((torch.arange(2**bits, device=x.device) + 0.5) / 2**bits * x.shape[1]).long()
        table = x.sort(1).values[:, at]
    for _ in range(rounds):
        i = assign(x, table)
        total = torch.zeros_like(table).scatter_add_(1, i, x)
        count = torch.zeros_like(table).scatter_add_(1, i, torch.ones_like(x))
        table = torch.where(count > 0, total / count.clamp(min=1), table).sort(1).values
    return table


def megabytes(model, bits):
    """Size of the released file: places, tables in half precision, and the rest in half precision."""
    size = 0
    for n, w in model.named_parameters():
        if any(a in n for a in AUXILIARY):
            continue
        b = bits.get(n)
        size += w.numel() * 2 if b is None else w.numel() * b / 8 + w.shape[0] // ROWS * 2**b * 2
    return size / 1e6


class Squeezed:
    def __init__(self, model, bits):
        named = dict(model.named_parameters())
        self.weights = {n: named[n] for n in bits}
        self.bits, self.tables, self.full = bits, {}, None

    @staticmethod
    def candidates(model):
        """The large matrices. Small and spatial filters stay as they are: they weigh little and suffer much."""
        return [
            n
            for n, w in model.named_parameters()
            if w.numel() >= 200_000 and w.shape[0] % ROWS == 0 and "depthwise" not in n and not any(a in n for a in AUXILIARY)
        ]

    @torch.no_grad()
    def press(self, rounds=1):
        """Put the squeezed weights in the model and keep the full ones aside."""
        assert self.full is None, "already pressed"
        self.full = {}
        for n, w in self.weights.items():
            self.full[n] = w.data.clone()
            x = w.data.float().reshape(w.shape[0] // ROWS, -1)
            first = n not in self.tables
            self.tables[n] = fit(x, self.bits[n], self.tables.get(n), 30 if first else rounds)
            w.data.copy_(self.tables[n].gather(1, assign(x, self.tables[n])).reshape(w.shape))

    @torch.no_grad()
    def release(self):
        """Put the full weights back, ready to receive an update."""
        for n, w in self.weights.items():
            w.data.copy_(self.full[n])
        self.full = None


def divergence(student, teacher, labels):
    """How far the student's guess for each piece of text is from the teacher's."""
    keep = labels != -100
    s, t = student[keep].float().log_softmax(-1), teacher[keep].float().log_softmax(-1)
    return torch.nn.functional.kl_div(s, t, log_target=True, reduction="batchmean")


@torch.no_grad()
def plan(model, batches, target, low=2, high=3):
    """Which matrices can live with fewer bits: squeeze each one alone and listen to what it breaks.

    Everything starts at `high`; the least harmful for the space they save go down to `low` until the file fits.
    """
    run = lambda x: model(**x).logits
    before = [run(x) for x in batches]
    harm = {}
    for n in Squeezed.candidates(model):
        one = Squeezed(model, {n: low})
        one.press()
        harm[n] = sum(divergence(run(x), b, x["labels"]).item() for x, b in zip(batches, before)) / len(batches)
        one.release()
    size = dict((n, w.numel()) for n, w in model.named_parameters())
    bits = dict.fromkeys(harm, high)
    for n in sorted(harm, key=lambda n: harm[n] / size[n]):
        if megabytes(model, bits) <= target:
            break
        bits[n] = low
    return bits, harm
