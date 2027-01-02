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

    /// Nothing, if the model began to repeat itself without end: what Pintainho wrote is better than that, and than stopping.
    fn write(&mut self, x: &[f32]) -> Result<Option<String>, String> {
        use transcribe_cpp::Error::{OutputRepetition, OutputTruncated};
        match self.0.run(x, &self.1) {
            Ok(r) => Ok(Some(r.text.trim().to_string())),
            Err(OutputTruncated { .. } | OutputRepetition { .. }) => Ok(None),
            Err(e) => Err(e.to_string()),
        }
    }
}

#[cfg(not(feature = "galo"))]
struct Galo;

#[cfg(not(feature = "galo"))]
impl Galo {
    fn new(_: &str) -> Result<Self, String> {
        Err("este programa foi feito sem o Galo: veja app/README.md".into())
    }

    fn write(&mut self, _: &[f32]) -> Result<Option<String>, String> {
        unreachable!()
    }
}

fn file(path: &str, a: &Args, m: &Models, galo: Option<&mut Galo>) -> Result<(), String> {
    let mut x = read_wav(path)?;
    let gain = Level::whole(&mut x);
    let t = Instant::now();
    if a.files.len() > 1 {
        println!("{path}");
    }
    if let Some(g) = galo {
        // Galo invents sentences where nobody speaks, so it does not get parts that are only silence.
        let mut f = Transcription::new(m, "pt", tinyasr::DEFAULT_BEAM)?;
        f.push(&x);
        f.finish();
        let words: Vec<Word> = f.flatten().collect();
        for (from, to) in parts(&words, x.len() as f32 / RATE as f32) {
            let y = &x[(from * RATE as f32) as usize..((to * RATE as f32) as usize).min(x.len())];
            let silent = y.iter().all(|v| v.abs() < 0.001 * gain);
            if silent && !words.iter().any(|w| w.start < to && w.end > from) {
                continue;
            }
            let line = g.write(y)?.unwrap_or_else(|| {
                let here = |w: &&Word| w.start < to && w.end > from;
                text(&words.iter().filter(here).cloned().collect::<Vec<_>>())
            });
            if !line.is_empty() {
                println!(
                    "{}{line}",
                    if a.times { clock(from) } else { String::new() }
                );
            }
        }
    } else {
        let mut f = Transcription::new(m, "pt", tinyasr::DEFAULT_BEAM)?;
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

/// Cuts of at most 30 s that cover all the sound, each in the longest pause between words of its second half.
fn parts(words: &[Word], end: f32) -> Vec<(f32, f32)> {
    const LONG: f32 = 30.0;
    let (mut out, mut from) = (vec![], 0.0f32);
    while end - from > LONG {
        let (mut quiet, limit) = (from + LONG / 2.0, from + LONG);
        let mut pause = (quiet, quiet);
        let after = words
            .iter()
            .filter(|w| w.end > from + LONG / 2.0)
            .map(|w| (w.start, w.end));
        for (start, stop) in after.chain([(limit, limit)]) {
            if start.min(limit) - quiet > pause.1 - pause.0 {
                pause = (quiet, start.min(limit));
            }
            quiet = quiet.max(stop);
            if quiet >= limit {
                break;
            }
        }
        let cut = (pause.0 + pause.1) / 2.0;
        out.push((from, cut));
        from = cut;
    }
    out.push((from, end));
    out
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
                        if let Some(better) = better.filter(|b| !b.is_empty()) {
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

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parts_cover_all_the_sound_and_cut_no_word() {
        let word = |start: f32| Word {
            text: "x".into(),
            start,
            end: start + 0.3,
            join: false,
        };
        let mut words: Vec<Word> = (0..200).map(|i| word(i as f32 * 0.5)).collect();
        words.extend((0..50).map(|i| word(500.0 + i as f32 * 0.5)));
        let p = parts(&words, 600.0);
        assert!(
            p[0].0 == 0.0 && p.last().unwrap().1 == 600.0 && p.windows(2).all(|w| w[0].1 == w[1].0),
            "{p:?}"
        );
        assert!(p.iter().all(|(a, b)| b > a && b - a <= 30.0), "{p:?}");
        for w in &words {
            assert_eq!(
                p.iter()
                    .filter(|(a, b)| *a <= w.start && w.end <= *b)
                    .count(),
                1,
                "{w:?} {p:?}"
            );
        }
        assert_eq!(parts(&[], 20.0), [(0.0, 20.0)]);
    }
}
