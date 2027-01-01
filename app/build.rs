//! The model travels inside the program: `GALOFONE_MODEL` is a .tzf.gz file, `GALOFONE_VAD` the Silero detector, also .gz.
use std::{env, fs, path::Path};

fn main() {
    for (key, name) in [
        ("GALOFONE_MODEL", "pintainho.tzf.gz"),
        ("GALOFONE_VAD", "silero_vad.onnx.gz"),
    ] {
        println!("cargo:rerun-if-env-changed={key}");
        let from = env::var(key).unwrap_or_else(|_| format!("models/{name}"));
        println!("cargo:rerun-if-changed={from}");
        fs::copy(&from, Path::new(&env::var("OUT_DIR").unwrap()).join(name))
            .unwrap_or_else(|e| panic!("{from}: {e}. Run ./get-models.sh first, or set {key}."));
    }
}
