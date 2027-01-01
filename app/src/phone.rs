//! What an app on a phone calls: `include/galofone.h` for Swift and C, `Galofone.kt` for Android.
use crate::sound::{Level, Resampler};
use crate::{pintainho, text};
use std::ffi::{CString, c_char};
use std::time::Instant;
use tinyasr::{Event, Models, Options, Session};

/// One conversation: sound goes in, text comes out.
pub struct Listener {
    session: Option<Session<'static>>, // dropped before the model it borrows
    model: *mut Models,
    resampler: Resampler,
    level: Level,
    answer: CString,
}

impl Listener {
    pub fn new(rate: u32) -> Result<Self, String> {
        if !(8_000..=192_000).contains(&rate) {
            return Err(format!("{rate} Hz is not a sample rate this reads"));
        }
        let model = Box::into_raw(Box::new(pintainho(None)?));
        let began = Instant::now();
        let options = Options {
            clock: Some(Box::new(move || began.elapsed().as_secs_f64())),
            ..Default::default()
        };
        // SAFETY: `model` stays until `drop`, which ends the session first.
        let session = Session::new(unsafe { &*model }, "pt", options)
            .inspect_err(|_| drop(unsafe { Box::from_raw(model) }))?;
        Ok(Self {
            session: Some(session),
            model,
            resampler: Resampler::new(rate),
            level: Level::default(),
            answer: CString::default(),
        })
    }

    /// The first line is the text that is now final and is to be added; the second replaces what was still open.
    pub fn push(&mut self, x: &[f32]) -> String {
        let mut x = self.resampler.push(x);
        self.level.push(&mut x);
        let events = self.session.as_mut().unwrap().push(&x);
        lines(events)
    }

    pub fn finish(&mut self) -> String {
        let mut x = self.resampler.finish();
        self.level.push(&mut x);
        let session = self.session.as_mut().unwrap();
        let mut events = session.push(&x);
        events.extend(session.finish());
        lines(events)
    }
}

impl Drop for Listener {
    fn drop(&mut self) {
        self.session = None;
        // SAFETY: made by `Box::into_raw` in `new`, and nothing borrows it any more.
        drop(unsafe { Box::from_raw(self.model) });
    }
}

fn lines(events: Vec<Event>) -> String {
    let (mut done, mut open) = (vec![], None);
    for e in events {
        match e {
            Event::Commit(words) if !words.is_empty() => {
                done.push(text(&words));
                open = Some(String::new());
            }
            Event::Partial { open: a, tail: b } => {
                open = Some([text(&a), text(&b)].join(" ").trim().to_string())
            }
            _ => {}
        }
    }
    match open {
        None => String::new(), // nothing new
        Some(open) => format!("{}\n{open}", done.join(" ")),
    }
}

/// # Safety
/// The result goes to `galofone_free` once.
#[unsafe(no_mangle)]
pub extern "C" fn galofone_new(rate: u32) -> *mut Listener {
    Listener::new(rate).map_or(std::ptr::null_mut(), |l| Box::into_raw(Box::new(l)))
}

/// # Safety
/// `l` comes from `galofone_new`; `x` points to `n` samples.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn galofone_push(l: *mut Listener, x: *const f32, n: usize) -> *const c_char {
    let Some(l) = (unsafe { l.as_mut() }) else {
        return std::ptr::null();
    };
    let x = if x.is_null() {
        &[]
    } else {
        unsafe { std::slice::from_raw_parts(x, n) }
    };
    l.answer = CString::new(l.push(x)).unwrap_or_default();
    l.answer.as_ptr()
}

/// # Safety
/// `l` comes from `galofone_new`.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn galofone_finish(l: *mut Listener) -> *const c_char {
    let Some(l) = (unsafe { l.as_mut() }) else {
        return std::ptr::null();
    };
    l.answer = CString::new(l.finish()).unwrap_or_default();
    l.answer.as_ptr()
}

/// # Safety
/// `l` comes from `galofone_new` and is not used again.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn galofone_free(l: *mut Listener) {
    if !l.is_null() {
        drop(unsafe { Box::from_raw(l) });
    }
}

#[cfg(target_os = "android")]
mod android {
    use super::Listener;
    use jni::JNIEnv;
    use jni::objects::{JClass, JFloatArray};
    use jni::sys::{jint, jlong, jstring};

    #[unsafe(no_mangle)]
    extern "system" fn Java_io_github_galofone_Galofone_open(
        _: JNIEnv,
        _: JClass,
        rate: jint,
    ) -> jlong {
        Listener::new(rate as u32).map_or(0, |l| Box::into_raw(Box::new(l)) as jlong)
    }

    #[unsafe(no_mangle)]
    extern "system" fn Java_io_github_galofone_Galofone_push(
        env: JNIEnv,
        _: JClass,
        l: jlong,
        x: JFloatArray,
        n: jint,
    ) -> jstring {
        let mut y = vec![0.0; n.max(0) as usize];
        // An error leaves a Java exception waiting, which is thrown on return.
        if env.get_float_array_region(x, 0, &mut y).is_err() {
            return std::ptr::null_mut();
        }
        let text = unsafe { &mut *(l as *mut Listener) }.push(&y);
        env.new_string(text)
            .map_or(std::ptr::null_mut(), |s| s.into_raw())
    }

    #[unsafe(no_mangle)]
    extern "system" fn Java_io_github_galofone_Galofone_finish(
        env: JNIEnv,
        _: JClass,
        l: jlong,
    ) -> jstring {
        let text = unsafe { &mut *(l as *mut Listener) }.finish();
        env.new_string(text)
            .map_or(std::ptr::null_mut(), |s| s.into_raw())
    }

    #[unsafe(no_mangle)]
    extern "system" fn Java_io_github_galofone_Galofone_close(_: JNIEnv, _: JClass, l: jlong) {
        drop(unsafe { Box::from_raw(l as *mut Listener) });
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_phone_writes_what_was_said() {
        let wav = include_bytes!("../tests/fala.wav");
        let x: Vec<f32> = wav[44..]
            .chunks_exact(2)
            .map(|b| i16::from_le_bytes([b[0], b[1]]) as f32 / 32768.0)
            .collect();
        let mut l = Listener::new(16_000).unwrap();
        let mut said = String::new();
        for part in x.chunks(1600) {
            said += l.push(part).lines().next().unwrap_or("");
        }
        said += l.finish().lines().next().unwrap_or("");
        let said = said.to_lowercase();
        assert_eq!(
            said.trim_end_matches(['.', '?', '!']),
            "vamos jogar ao jogo do galo"
        );
    }

    #[test]
    fn a_phone_hears_nothing_in_silence_and_can_start_again() {
        for rate in [16_000, 48_000] {
            let l = galofone_new(rate);
            assert!(!l.is_null());
            for _ in 0..30 {
                let x = vec![0.0f32; rate as usize / 10];
                let s = unsafe { std::ffi::CStr::from_ptr(galofone_push(l, x.as_ptr(), x.len())) };
                assert_eq!(s.to_str().unwrap().trim(), "");
            }
            let s = unsafe { std::ffi::CStr::from_ptr(galofone_finish(l)) };
            assert_eq!(s.to_str().unwrap().trim(), "");
            unsafe { galofone_free(l) };
        }
        assert!(galofone_new(5).is_null());
        assert!(unsafe { galofone_push(std::ptr::null_mut(), std::ptr::null(), 0) }.is_null());
    }
}
