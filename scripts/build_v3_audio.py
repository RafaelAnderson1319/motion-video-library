import json
import subprocess
import wave
from pathlib import Path
import numpy as np

SR = 44100
OUT_DIR = Path(r"C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library\brands\atelie-brincante\video_03_fechamento_grade")
AUDIO_DIR = OUT_DIR / "audio"
FFMPEG = r"C:\Users\PICHAU\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"

rng = np.random.default_rng(202703)

def add_sig(buf, sig, start_sec, gain=1.0, pan=0.0):
    N = len(buf)
    i0 = int(round(start_sec * SR))
    if i0 >= N or i0 < 0:
        return
    sig = np.asarray(sig, dtype=np.float32)
    i1 = min(N, i0 + len(sig))
    seg = sig[:i1 - i0] * gain
    gl = np.sqrt(0.5 * (1.0 - pan))
    gr = np.sqrt(0.5 * (1.0 + pan))
    buf[i0:i1, 0] += seg * gl
    buf[i0:i1, 1] += seg * gr

def bandpass_noise(dur_sec, low_hz, high_hz):
    n = max(64, int(SR * dur_sec))
    x = rng.standard_normal(n).astype(np.float32)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    X = np.fft.rfft(x)
    X *= ((freqs >= low_hz) & (freqs <= high_hz)).astype(np.float32)
    y = np.fft.irfft(X, n=n).astype(np.float32)
    return y / (np.max(np.abs(y)) + 1e-6)

def sfx_whoosh(dur=0.20, pitch_up=True):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.sin(np.pi * t / dur) ** 1.6
    n = bandpass_noise(dur, 420, 4400 if pitch_up else 2600)
    f0, f1 = (190, 580) if pitch_up else (430, 130)
    sweep = np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, len(t))) / SR) * 0.25
    return (n * 0.72 + sweep) * env

def sfx_paper_flip(dur=0.20):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.sin(np.pi * t / dur) ** 1.3 * np.exp(-t * 5.0)
    crisp = bandpass_noise(dur, 1200, 6200) * 0.75
    thump = np.sin(2 * np.pi * (160 - 70 * t / dur) * t) * np.exp(-t * 24) * 0.35
    return crisp * env + thump

def sfx_tape_pop(dur=0.18):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    pop = np.sin(2 * np.pi * np.cumsum(np.linspace(260, 75, len(t))) / SR) * np.exp(-t * 24) * 0.75
    stick = bandpass_noise(dur, 900, 3800) * np.exp(-t * 28) * 0.35
    return pop + stick

def sfx_ui_pop(dur=0.11):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 440 + 680 * (1 - np.exp(-t * 48))
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 34) * 0.90

def sfx_ui_ding(dur=0.36):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return (np.sin(2*np.pi*1046.5*t) + 0.42*np.sin(2*np.pi*2093.0*t) + 0.2*np.sin(2*np.pi*1568.0*t)) * np.exp(-t * 9.5) * 0.65

def sfx_riser_reveal(dur=0.80):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    p = t / dur
    freq = 250 + 760 * (p ** 2.1)
    tone = np.sin(2 * np.pi * np.cumsum(freq) / SR) * (p ** 1.5) * 0.42
    air = bandpass_noise(dur, 900, 5400) * (p ** 1.8) * 0.42
    return (tone + air) * (1 - np.exp(-(1 - p) * 28))

def sfx_sharp_click(dur=0.13):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    imp = (0.75*np.sin(2*np.pi*2800*t) + 0.55*np.sin(2*np.pi*5400*t)) * np.exp(-t * 110)
    snap = bandpass_noise(dur, 2000, 9000) * np.exp(-t * 85) * 0.75
    punch = np.sin(2*np.pi*175*t) * np.exp(-t * 50) * 0.48
    return imp + snap + punch

def sfx_school_bell(dur=3.2):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    partials = [(880.0, 1.0, 1.6), (1760.0, 0.48, 2.3), (2642.0, 0.28, 3.1), (528.0, 0.35, 1.35)]
    y = np.zeros_like(t)
    att = 1.0 - np.exp(-t * 220)
    for f, a, dec in partials:
        y += a * np.sin(2 * np.pi * f * t) * np.exp(-t * dec)
    return (y * att) / (np.max(np.abs(y)) + 1e-6)

def synth_kick(dur=0.22):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 128 * np.exp(-t * 24) + 48
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 14)

def synth_clap(dur=0.14):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = (np.exp(-t * 32) + 0.5 * np.exp(-((t - 0.012)/0.008)**2))
    return bandpass_noise(dur, 1100, 6200) * env * 0.42

def synth_hat(dur=0.055):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return bandpass_noise(dur, 6200, 13000) * np.exp(-t * 70) * 0.16

def synth_bass_note(freq, dur=0.24):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = (1 - np.exp(-t * 120)) * np.exp(-t * 7.5)
    return (0.72*np.sin(2*np.pi*freq*t) + 0.25*np.sin(2*np.pi*freq*2*t) + 0.10*np.sin(2*np.pi*freq*3*t)) * env

def synth_chord_stab(freqs, dur=0.45):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = (1 - np.exp(-t * 90)) * np.exp(-t * 5.2)
    y = np.zeros_like(t)
    for f in freqs:
        y += np.sin(2*np.pi*f*t) * 0.26 + np.sin(2*np.pi*f*2*t) * 0.06
    return y * env

def build_upbeat_music(total_dur, t_stop, t_resume):
    N = int(round(total_dur * SR))
    buf = np.zeros((N, 2), dtype=np.float32)
    bpm = 118.0
    beat = 60.0 / bpm
    step16 = beat / 4.0

    # Bright joyful funk-pop progression (Cmaj7 -> Am7 -> Fmaj7 -> G6)
    bass_prog = [130.81, 110.00, 87.31, 98.00]
    chords = [
        [261.63, 329.63, 392.00, 493.88],
        [220.00, 261.63, 329.63, 392.00],
        [349.23, 440.00, 523.25, 659.25],
        [392.00, 493.88, 587.33, 659.25],
    ]
    kick_s, clap_s, hat_s = synth_kick(), synth_clap(), synth_hat()

    step_idx = 0
    while True:
        t = step_idx * step16
        if t >= total_dur - 0.1:
            break
        if not ((t >= t_stop) and (t < t_resume)):
            bar = (step_idx // 16) % 4
            sub = step_idx % 16
            energy = 0.72 if t < t_stop else 0.68
            if sub in (0, 8):
                add_sig(buf, kick_s, t, gain=0.22 * energy)
            elif sub in (6, 14):
                add_sig(buf, kick_s, t, gain=0.14 * energy)
            if sub in (4, 12):
                add_sig(buf, clap_s, t, gain=0.14 * energy, pan=0.05)
            if sub % 2 == 0:
                add_sig(buf, hat_s, t, gain=(0.11 if sub % 4 == 2 else 0.065) * energy, pan=-0.12)
            if sub in (0, 3, 6, 10, 12):
                f_b = bass_prog[bar] * (2.0 if sub == 10 else 1.0)
                add_sig(buf, synth_bass_note(f_b, 0.22), t, gain=0.16 * energy)
            if sub in (0, 6):
                add_sig(buf, synth_chord_stab(chords[bar], 0.42), t, gain=0.11 * energy, pan=(-0.15 if sub == 0 else 0.15))
        step_idx += 1

    i_stop = int(round(t_stop * SR))
    i_res = int(round(t_resume * SR))
    ramp = int(0.012 * SR)
    if i_stop < N:
        buf[max(0, i_stop - ramp):i_stop] *= np.linspace(1.0, 0.0, min(ramp, i_stop))[:, None]
        buf[i_stop:min(N, i_res)] = 0.0
    return buf

def load_pcm(mp3_path):
    raw = subprocess.check_output([
        FFMPEG, "-v", "error", "-i", str(mp3_path),
        "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", str(SR), "-"
    ])
    return np.frombuffer(raw, dtype=np.float32)

def main():
    tl = json.loads((OUT_DIR / "master_timeline.json").read_text(encoding="utf-8"))
    total_dur = tl["total_duration"]
    N = int(round(total_dur * SR))
    kp = tl["key_sync_points"]

    music = build_upbeat_music(total_dur, kp["t_music_stop"], kp["t_bell"] + 0.12)
    sfx_buf = np.zeros((N, 2), dtype=np.float32)
    vo_buf = np.zeros((N, 2), dtype=np.float32)
    duck = np.ones(N, dtype=np.float32)

    sfx_map = {
        "whoosh_punch": lambda: sfx_whoosh(0.20, False),
        "whoosh_up": lambda: sfx_whoosh(0.20, True),
        "paper_flip": lambda: sfx_paper_flip(0.20),
        "tape_pop": lambda: sfx_tape_pop(0.18),
        "ui_pop": lambda: sfx_ui_pop(0.11),
        "ui_ding": lambda: sfx_ui_ding(0.35),
        "riser_reveal": lambda: sfx_riser_reveal(0.75),
        "sharp_click": lambda: sfx_sharp_click(0.13),
        "school_bell": lambda: sfx_school_bell(3.1),
    }

    for ev in tl["sfx_events"]:
        fn = sfx_map.get(ev["type"])
        if fn:
            add_sig(sfx_buf, fn(), ev["time_sec"], gain=ev.get("gain", 0.55), pan=ev.get("pan", 0.0))

    for clip in tl["audio_clips"]:
        pcm = load_pcm(clip["file"])
        rms = np.sqrt(np.mean(pcm ** 2)) + 1e-6
        pcm = np.clip(pcm * (0.24 / rms), -0.94, 0.94)
        i0 = int(round(clip["t_start"] * SR))
        i1 = min(N, i0 + len(pcm))
        vo_buf[i0:i1, 0] += pcm[:i1 - i0]
        vo_buf[i0:i1, 1] += pcm[:i1 - i0]
        pad = int(0.10 * SR)
        duck[max(0, i0 - pad):min(N, i1 + pad)] = 0.55

    k = int(0.06 * SR)
    duck = np.convolve(duck, np.ones(k, dtype=np.float32) / k, mode="same")

    final = music * duck[:, None] + sfx_buf * 0.95 + vo_buf * 1.12
    fade_n = int(0.90 * SR)
    final[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]
    final = np.tanh(final * 1.12) * 0.94

    wav_path = AUDIO_DIR / "video_03_audio.wav"
    pcm16 = (np.clip(final, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())

    m4a_path = AUDIO_DIR / "video_03_audio.m4a"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(wav_path), "-c:a", "aac", "-b:a", "192k", str(m4a_path)], check=True)
    print("V3 AUDIO MASTER READY:", m4a_path)

if __name__ == "__main__":
    main()
