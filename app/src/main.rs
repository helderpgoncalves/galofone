use cpal::traits::{DeviceTrait, HostTrait, StreamTrait};
use galofone::sound::{Level, RATE, Resampler, mono, read_wav};
use galofone::text;
use std::io::{IsTerminal, Write};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, mpsc};
use std::time::{Duration, Instant};
use tinyasr::{Event, Models, Options, Session, Transcription, Word};

const HELP: &str = "\
Galofone: fala em português de Portugal para texto, no próprio aparelho. O som nunca sai daqui.

  galofone FICHEIRO.wav...          escreve o que foi dito
  galofone --vivo                   escreve enquanto se fala ao microfone (Enter para acabar)

  --tempos                          a hora de cada frase
  --nomes \"Barcelos, Joana Pires\"   nomes a que deve estar atento
  --galo galo-v1-Q4_K_M.gguf        o texto final é escrito pelo modelo grande
  --pintainho FICHEIRO.tzf          outro modelo pequeno, em vez do que vem no programa
  --medir                           no fim, diz quanto tempo levou

Speech to text for European Portuguese. In English: --live, --times, --names, --galo, --pintainho, --measure.";

#[derive(Default)]
struct Args {
    files: Vec<String>,
    live: bool,
    times: bool,
    measure: bool,
    names: Vec<String>,
    galo: Option<String>,
    pintainho: Option<String>,
}

fn args() -> Result<Args, String> {
    let (mut a, mut it) = (Args::default(), std::env::args().skip(1));
    while let Some(x) = it.next() {
        let mut value = || it.next().ok_or(format!("falta o valor de {x}"));
        match x.as_str() {
            "--vivo" | "--live" => a.live = true,
            "--tempos" | "--times" => a.times = true,
            "--medir" | "--measure" => a.measure = true,
            "--nomes" | "--names" => {
                a.names = value()?
                    .split(',')
                    .map(|n| n.trim().to_string())
                    .filter(|n| !n.is_empty())
                    .collect()
            }
            "--galo" => a.galo = Some(value()?),
            "--pintainho" => a.pintainho = Some(value()?),
            "-h" | "--help" | "--ajuda" => {
                println!("{HELP}");
                std::process::exit(0);
            }
            "-V" | "--version" => {
                println!("galofone {}", env!("CARGO_PKG_VERSION"));
                std::process::exit(0);
            }
            _ if x.starts_with('-') => return Err(format!("não conheço a opção {x}")),
            _ => a.files.push(x),
        }
    }
    if a.files.is_empty() != a.live {
        return Err(HELP.into());
    }
    Ok(a)
}

fn clock(s: f32) -> String {
    let s = s.max(0.0) as u32;
    format!("[{:02}:{:02}:{:02}] ", s / 3600, s / 60 % 60, s % 60)
}

/// The large model, when it was asked for.
#[cfg(feature = "galo")]
struct Galo(transcribe_cpp::Session, transcribe_cpp::RunOptions);

#[cfg(feature = "galo")]
impl Galo {
    fn new(path: &str) -> Result<Self, String> {
        let session = transcribe_cpp::Model::load(path)
            .and_then(|m| m.session())
            .map_err(|e| format!("{path}: {e}"))?;
        Ok(Self(
            session,
            transcribe_cpp::RunOptions {
                language: Some("pt".into()),
                ..Default::default()
            },
        ))
    }

    fn write(&mut self, x: &[f32]) -> Result<String, String> {
        self.0
            .run(x, &self.1)
            .map(|r| r.text.trim().to_string())
            .map_err(|e| e.to_string())
    }
}

#[cfg(not(feature = "galo"))]
struct Galo;

#[cfg(not(feature = "galo"))]
impl Galo {
    fn new(_: &str) -> Result<Self, String> {
        Err("este programa foi feito sem o Galo: veja app/README.md".into())
    }

    fn write(&mut self, _: &[f32]) -> Result<String, String> {
        unreachable!()
    }
}

fn file(path: &str, a: &Args, m: &Models, galo: Option<&mut Galo>) -> Result<(), String> {
    let mut x = read_wav(path)?;
    Level::whole(&mut x);
    let t = Instant::now();
    if a.files.len() > 1 {
        println!("{path}");
    }
    if let Some(g) = galo {
        println!("{}", g.write(&x)?);
    } else {
        let mut f = Transcription::new(m, "pt", 0)?;
        let names: Vec<&str> = a.names.iter().map(String::as_str).collect();
        f.set_context_phrases(&names, 1.5);
        let mut line: Vec<Word> = vec![];
        let mut show = |words: Vec<Word>, end: bool| {
            for w in words {
                line.push(w);
                if line.last().unwrap().text.ends_with(['.', '?', '!']) {
                    say(&std::mem::take(&mut line), a.times);
                }
            }
            if end {
                say(&std::mem::take(&mut line), a.times);
            }
        };
        for part in x.chunks(RATE as usize * 30) {
            f.push(part);
            for words in f.by_ref() {
                show(words, false);
            }
        }
        f.finish();
        for words in f {
            show(words, false);
        }
        show(vec![], true);
    }
    if a.measure {
        let (long, took) = (x.len() as f32 / RATE as f32, t.elapsed().as_secs_f32());
        eprintln!(
            "{long:.1} s de som em {took:.2} s: {:.0} vezes mais depressa do que a fala",
            long / took
        );
    }
    Ok(())
}

fn say(words: &[Word], times: bool) {
    if let Some(first) = words.first() {
        println!(
            "{}{}",
            if times {
                clock(first.start)
            } else {
                String::new()
            },
            text(words)
        );
    }
}

fn listen<T>(
    mic: &cpal::Device,
    kind: &cpal::SupportedStreamConfig,
    send: mpsc::Sender<Vec<f32>>,
) -> Result<cpal::Stream, cpal::BuildStreamError>
where
    T: cpal::SizedSample,
    f32: cpal::FromSample<T>,
{
    let channels = kind.channels() as usize;
    mic.build_input_stream(
        &kind.config(),
        move |x: &[T], _: &_| {
            let x: Vec<f32> = x.iter().map(|&v| cpal::Sample::from_sample(v)).collect();
            drop(send.send(mono(&x, channels)));
        },
        |e| eprintln!("microfone: {e}"),
        None,
    )
}

fn live(a: &Args, m: &Models, mut galo: Option<Galo>) -> Result<(), String> {
    let mic = cpal::default_host()
        .default_input_device()
        .ok_or("não encontrei microfone")?;
    let kind = mic
        .default_input_config()
        .map_err(|e| format!("microfone: {e}"))?;
    let (send, heard) = mpsc::channel::<Vec<f32>>();
    let stream = match kind.sample_format() {
        cpal::SampleFormat::F32 => listen::<f32>(&mic, &kind, send),
        cpal::SampleFormat::I16 => listen::<i16>(&mic, &kind, send),
        cpal::SampleFormat::I32 => listen::<i32>(&mic, &kind, send),
        cpal::SampleFormat::U8 => listen::<u8>(&mic, &kind, send),
        other => {
            return Err(format!(
                "o microfone dá som em {other}, que ainda não sei ler"
            ));
        }
    }
    .map_err(|e| format!("microfone: {e}"))?;
    stream.play().map_err(|e| format!("microfone: {e}"))?;
    eprintln!("A ouvir. Enter para acabar.");

    let stop = Arc::new(AtomicBool::new(false));
    let enter = stop.clone();
    std::thread::spawn(move || {
        if std::io::stdin()
            .read_line(&mut String::new())
            .is_ok_and(|n| n > 0)
        {
            enter.store(true, Ordering::Relaxed);
        }
    });

    let (began, screen) = (Instant::now(), std::io::stdout().is_terminal());
    let mut s = Session::new(
        m,
        "pt",
        Options {
            clock: Some(Box::new(move || began.elapsed().as_secs_f64())),
            ..Default::default()
        },
    )?;
    let mut to = Resampler::new(kind.sample_rate().0);
    let mut level = Level::default();
    let (mut kept, mut from) = (Vec::<f32>::new(), 0usize); // sound since the last finished sentence, for Galo
    loop {
        let mut x = match heard.recv_timeout(Duration::from_secs(5)) {
            Ok(x) => x,
            Err(mpsc::RecvTimeoutError::Timeout) => {
                return Err("o microfone deixou de dar som".into());
            }
            Err(_) => return Ok(()),
        };
        x.extend(heard.try_iter().flatten());
        let mut x = to.push(&x);
        level.push(&mut x);
        if galo.is_some() {
            kept.extend_from_slice(&x);
        }
        let ended = stop.load(Ordering::Relaxed);
        let mut events = s.push(&x);
        if ended {
            events.extend(s.finish());
        }
        for e in events {
            match e {
                Event::Commit(words) if !words.is_empty() => {
                    let (start, end) = (words[0].start, words.last().unwrap().end);
                    let mut line = text(&words);
                    if let Some(g) = &mut galo {
                        let place = |t: f32| {
                            ((t.max(0.0) * RATE as f32) as usize)
                                .saturating_sub(from)
                                .min(kept.len())
                        };
                        let better = g.write(&kept[place(start - 0.2)..place(end + 0.3)])?;
                        if !better.is_empty() {
                            line = better;
                        }
                        let done = place(end);
                        kept.drain(..done);
                        from += done;
                    }
                    if screen {
                        print!("\r\x1b[J");
                    }
                    println!(
                        "{}{line}",
                        if a.times { clock(start) } else { String::new() }
                    );
                }
                Event::Partial { open, tail } if screen => {
                    let line = [text(&open), text(&tail)].join(" ");
                    let from = line.char_indices().rev().nth(99).map_or(0, |(i, _)| i); // one line of the screen
                    print!("\r\x1b[J\x1b[2m{}\x1b[0m", &line[from..]);
                    let _ = std::io::stdout().flush();
                }
                _ => {}
            }
        }
        if ended {
            return Ok(());
        }
    }
}

fn main() {
    let run = || -> Result<(), String> {
        let a = args()?;
        let m = galofone::pintainho(a.pintainho.as_deref())?;
        let mut galo = a.galo.as_deref().map(Galo::new).transpose()?;
        if a.live {
            return live(&a, &m, galo);
        }
        a.files
            .iter()
            .try_for_each(|f| file(f, &a, &m, galo.as_mut()))
    };
    if let Err(e) = run() {
        eprintln!("{e}");
        std::process::exit(1);
    }
}
