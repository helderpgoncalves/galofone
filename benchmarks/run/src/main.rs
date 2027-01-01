//! run MODEL.gguf LANGUAGE|- FILE.wav...: prints each path, then on one line what the model wrote. The same for every model.
use transcribe_cpp::{Model, RunOptions};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let a: Vec<String> = std::env::args().collect();
    let mut session = Model::load(&a[1])?.session()?;
    let options = RunOptions {
        language: (a[2] != "-").then(|| a[2].clone()),
        ..Default::default()
    };
    for f in &a[3..] {
        let x: Result<Vec<f32>, _> = hound::WavReader::open(f)?
            .samples::<i16>()
            .map(|v| v.map(|v| v as f32 / 32768.0))
            .collect();
        println!(
            "{f}\n{}",
            session.run(&x?, &options)?.text.replace('\n', " ")
        );
    }
    Ok(())
}
