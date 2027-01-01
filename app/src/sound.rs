//! Sound in, 16 kHz mono out.
use std::f32::consts::PI;

pub const RATE: u32 = 16_000;

/// Changes the sample rate as the sound arrives: a windowed sinc, so that nothing above 8 kHz folds back into the voice.
pub struct Resampler {
    step: f64,
    at: f64,
    width: usize,
    cut: f32,
    past: Vec<f32>,
}

impl Resampler {
    pub fn new(from: u32) -> Self {
        let cut = (RATE as f32 / from as f32).min(1.0) * 0.95;
        let width = (16.0 / cut).ceil() as usize;
        Self {
            step: from as f64 / RATE as f64,
            at: width as f64,
            width,
            cut,
            past: vec![0.0; width],
        }
    }

    pub fn push(&mut self, x: &[f32]) -> Vec<f32> {
        if self.step == 1.0 {
            return x.to_vec();
        }
        self.past.extend_from_slice(x);
        let mut out = Vec::with_capacity((x.len() as f64 / self.step) as usize + 1);
        while (self.at as usize) + self.width < self.past.len() {
            let i = self.at as usize;
            let part = (self.at - i as f64) as f32;
            let (mut sum, mut total) = (0.0, 0.0);
            for (k, &s) in self.past[i + 1 - self.width..=i + self.width]
                .iter()
                .enumerate()
            {
                let d = k as f32 + 1.0 - self.width as f32 - part;
                let w = (PI * d / (2.0 * self.width as f32)).cos().powi(2) * sinc(d * self.cut);
                sum += w * s;
                total += w;
            }
            out.push(sum / total);
            self.at += self.step;
        }
        let done = (self.at as usize).saturating_sub(self.width);
        self.past.drain(..done);
        self.at -= done as f64;
        out
    }

    /// The last bit of sound, which was waiting for what came after it.
    pub fn finish(&mut self) -> Vec<f32> {
        let rest = vec![0.0; if self.step == 1.0 { 0 } else { self.width }];
        self.push(&rest)
    }
}

/// Brings a voice from across the room to the level the detector of speech expects.
pub struct Level {
    peak: f32,
}

const LOUD: f32 = 0.7;
const MOST: f32 = 30.0; // beyond this it is the noise of the microphone that grows

impl Default for Level {
    fn default() -> Self {
        Self { peak: LOUD / 4.0 }
    }
}

impl Level {
    /// All the sound is known: one gain for the whole of it, which is returned.
    pub fn whole(x: &mut [f32]) -> f32 {
        let peak = x.iter().fold(0.0f32, |m, v| m.max(v.abs()));
        let gain = (LOUD / peak.max(1e-6)).min(MOST);
        x.iter_mut().for_each(|v| *v *= gain);
        gain
    }

    /// Sound as it arrives: falls at once when somebody speaks up, rises slowly (half in 5 s) when voices are far.
    pub fn push(&mut self, x: &mut [f32]) {
        for v in x {
            self.peak = (self.peak * 0.999_991_3).max(v.abs()).max(LOUD / MOST);
            *v *= LOUD / self.peak;
        }
    }
}

fn sinc(x: f32) -> f32 {
    if x.abs() < 1e-6 {
        1.0
    } else {
        (PI * x).sin() / (PI * x)
    }
}

/// Channels side by side become one.
pub fn mono(x: &[f32], channels: usize) -> Vec<f32> {
    x.chunks_exact(channels)
        .map(|c| c.iter().sum::<f32>() / channels as f32)
        .collect()
}

#[cfg(feature = "program")]
pub fn read_wav(path: &str) -> Result<Vec<f32>, String> {
    let mut file = hound::WavReader::open(path)
        .map_err(|e| format!("{path}: {e} (only WAV files are read)"))?;
    let kind = file.spec();
    let x: Result<Vec<f32>, _> = match kind.sample_format {
        hound::SampleFormat::Float => file.samples::<f32>().collect(),
        hound::SampleFormat::Int => {
            let top = (1i64 << (kind.bits_per_sample - 1)) as f32;
            file.samples::<i32>()
                .map(|s| s.map(|s| s as f32 / top))
                .collect()
        }
    };
    let x = mono(
        &x.map_err(|e| format!("{path}: {e}"))?,
        kind.channels as usize,
    );
    let mut to = Resampler::new(kind.sample_rate);
    let mut y = to.push(&x);
    y.extend(to.finish());
    Ok(y)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn tone(hz: f32, rate: u32) -> Vec<f32> {
        (0..rate)
            .map(|i| (2.0 * PI * hz * i as f32 / rate as f32).sin())
            .collect()
    }

    fn power(x: &[f32]) -> f32 {
        (x.iter().map(|v| v * v).sum::<f32>() / x.len() as f32).sqrt()
    }

    #[test]
    fn a_voice_passes_and_what_cannot_be_kept_does_not_fold_back() {
        for rate in [44_100, 48_000, 8_000] {
            let mut r = Resampler::new(rate);
            let mut y = vec![];
            for part in tone(1000.0, rate).chunks(441) {
                y.extend(r.push(part)); // in pieces, as a microphone gives it
            }
            y.extend(r.finish());
            assert!(
                (y.len() as i32 - RATE as i32).abs() < 40,
                "{rate}: {}",
                y.len()
            );
            let want = tone(1000.0, RATE);
            let gap = y[400..15_000]
                .iter()
                .zip(&want[400..])
                .map(|(a, b)| (a - b).abs())
                .fold(0.0, f32::max);
            assert!(gap < 0.02, "{rate}: {gap}");
        }
        let mut far: Vec<f32> = tone(300.0, RATE)
            .iter()
            .map(|v| v * 0.03)
            .collect::<Vec<_>>()
            .repeat(20);
        let mut level = Level::default();
        level.push(&mut far);
        assert!((power(&far[RATE as usize * 18..]) - 0.7 / 2f32.sqrt()).abs() < 0.02);
        assert!(far.iter().all(|v| v.abs() <= 0.701));
        let y = Resampler::new(48_000).push(&tone(11_000.0, 48_000));
        assert!(power(&y[400..15_000]) < 0.01);
    }
}
