//! Galofone: European Portuguese speech to text on your own device. The sound never leaves it.
pub mod phone;
pub mod sound;

use std::io::Read;

static MODEL: &[u8] = include_bytes!(concat!(env!("OUT_DIR"), "/pintainho.tzf.gz"));
static VAD: &[u8] = include_bytes!(concat!(env!("OUT_DIR"), "/silero_vad.onnx.gz"));

fn unpack(x: &[u8]) -> Vec<u8> {
    let mut out = vec![];
    flate2::read::GzDecoder::new(x)
        .read_to_end(&mut out)
        .expect("the model inside the program is damaged");
    out
}

/// Pintainho, ready to listen. `other`: a .tzf file to use in place of the one inside the program.
pub fn pintainho(other: Option<&str>) -> Result<tinyasr::Models, String> {
    let asr = match other {
        Some(path) => std::fs::read(path).map_err(|e| format!("{path}: {e}"))?,
        None => unpack(MODEL),
    };
    let vad = unpack(VAD);
    let mut m = tinyasr::Models::load(tinyasr::Files {
        asr: &asr,
        vad: &vad,
    })
    .map_err(|e| e.to_string())?;
    m.set_threads(std::thread::available_parallelism().map_or(1, |n| (n.get() / 2).clamp(1, 4)));
    Ok(m)
}

/// Words as a person writes them.
pub fn text(words: &[tinyasr::Word]) -> String {
    let mut out = String::new();
    for w in words {
        if !out.is_empty() && !w.join {
            out.push(' ');
        }
        out.push_str(&w.text);
    }
    out
}
