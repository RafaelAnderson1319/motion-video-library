import json
import subprocess
import wave
from pathlib import Path
import numpy as np

SR = 44100
OUT_DIR = Path(r"C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library\brands\atelie-brincante\grade_02_carrosseis\carrossel_02\video")
AUDIO_DIR = OUT_DIR / "audio"
FFMPEG = r"C:\Users\PICHAU\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
rng = np.random.default_rng(20270223)

def add_sig(buf, sig, start_sec, gain=1.0, pan=0.0):
    N = len(buf)
    i0 = int(round(start_sec * SR))
    if i0 >= N or i0 < 0: return
    sig = np.asarray(sig, dtype=np.float32)
    i1 = min(N, i0 + len(sig))
    seg = sig[:i1 - i0] * gain
    buf[i0:i1, 0] += seg * np.sqrt(0.5 * (1.0 - pan))
    buf[i0:i1, 1] += seg * np.sqrt(0.5 * (1.0 + pan))

def bp_noise(dur, lo, hi):
    n = max(64, int(SR * dur))
    x = rng.standard_normal(n).astype(np.float32)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    X = np.fft.rfft(x) * ((f >= lo) & (f <= hi)).astype(np.float32)
    y = np.fft.irfft(X, n=n).astype(np.float32)
    return y / (np.max(np.abs(y)) + 1e-6)

def sfx_whoosh(dur=0.20, up=True):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.sin(np.pi * t / dur) ** 1.6
    f0, f1 = (190, 580) if up else (430, 130)
    return (bp_noise(dur, 420, 4200 if up else 2600)*0.72 + np.sin(2*np.pi*np.cumsum(np.linspace(f0, f1, len(t)))/SR)*0.25) * env

def sfx_paper_flip(dur=0.20):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return bp_noise(dur, 1200, 6200)*0.75*(np.sin(np.pi*t/dur)**1.3)*np.exp(-t*5) + np.sin(2*np.pi*(160-70*t/dur)*t)*np.exp(-t*24)*0.35

def sfx_scissors(dur=0.15):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return (np.sin(2*np.pi*4300*t)+0.65*np.sin(2*np.pi*6550*t))*np.exp(-t*38)*0.35 + bp_noise(dur, 2400, 8200)*np.exp(-t*28)*0.55 + np.sin(2*np.pi*2100*t)*np.exp(-((t-0.055)/0.010)**2)*0.55

def sfx_clock_tick(dur=0.07):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return (np.sin(2*np.pi*1850*t)*0.7 + np.sin(2*np.pi*3900*t)*0.4)*np.exp(-t*95) + bp_noise(dur, 2000, 7000)*np.exp(-t*85)*0.35

def sfx_ui_pop(dur=0.11):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return np.sin(2*np.pi*np.cumsum(440+680*(1-np.exp(-t*48)))/SR)*np.exp(-t*34)*0.90

def sfx_ui_ding(dur=0.35):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return (np.sin(2*np.pi*1046.5*t)+0.42*np.sin(2*np.pi*2093.0*t))*np.exp(-t*9.5)*0.65

def sfx_sharp_click(dur=0.13):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return (0.75*np.sin(2*np.pi*2800*t)+0.55*np.sin(2*np.pi*5400*t))*np.exp(-t*110) + bp_noise(dur, 2000, 9000)*np.exp(-t*85)*0.75 + np.sin(2*np.pi*175*t)*np.exp(-t*50)*0.48

def sfx_school_bell(dur=3.1):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    y = sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f, a, d in [(880,1.0,1.6),(1760,0.48,2.3),(2642,0.28,3.1),(528,0.35,1.35)])
    y *= (1.0 - np.exp(-t*220))
    return y / (np.max(np.abs(y)) + 1e-6)

def build_music(total_dur, t_stop, t_resume):
    N = int(round(total_dur * SR))
    buf = np.zeros((N, 2), dtype=np.float32)
    bpm = 116.0
    step16 = (60.0 / bpm) / 4.0
    bass_prog = [87.31, 98.00, 110.00, 130.81]
    chords = [
        [349.23, 440.00, 523.25, 659.25],
        [392.00, 493.88, 587.33, 659.25],
        [440.00, 523.25, 659.25, 783.99],
        [261.63, 329.63, 392.00, 493.88],
    ]
    t_k = np.linspace(0, 0.22, int(SR*0.22), endpoint=False)
    kick = np.sin(2*np.pi*np.cumsum(128*np.exp(-t_k*24)+48)/SR)*np.exp(-t_k*14)
    t_c = np.linspace(0, 0.14, int(SR*0.14), endpoint=False)
    clap = bp_noise(0.14, 1100, 6200)*(np.exp(-t_c*32)+0.5*np.exp(-((t_c-0.012)/0.008)**2))*0.42
    t_h = np.linspace(0, 0.055, int(SR*0.055), endpoint=False)
    hat = bp_noise(0.055, 6200, 13000)*np.exp(-t_h*70)*0.16

    idx = 0
    while True:
        t = idx * step16
        if t >= total_dur - 0.1: break
        if not (t_stop <= t < t_resume):
            bar, sub = (idx // 16) % 4, idx % 16
            en = 0.72 if t < t_stop else 0.68
            if sub in (0, 8): add_sig(buf, kick, t, 0.22*en)
            elif sub in (6, 14): add_sig(buf, kick, t, 0.14*en)
            if sub in (4, 12): add_sig(buf, clap, t, 0.14*en, 0.05)
            if sub % 2 == 0: add_sig(buf, hat, t, (0.11 if sub%4==2 else 0.065)*en, -0.12)
            if sub in (0, 3, 6, 10, 12):
                fb = bass_prog[bar] * (2.0 if sub == 10 else 1.0)
                tb = np.linspace(0, 0.22, int(SR*0.22), endpoint=False)
                bn = (0.72*np.sin(2*np.pi*fb*tb)+0.25*np.sin(2*np.pi*fb*2*tb))*(1-np.exp(-tb*120))*np.exp(-tb*7.5)
                add_sig(buf, bn, t, 0.16*en)
            if sub in (0, 6):
                tc = np.linspace(0, 0.42, int(SR*0.42), endpoint=False)
                ch = sum(np.sin(2*np.pi*f*tc)*0.26 for f in chords[bar])*(1-np.exp(-tc*90))*np.exp(-tc*5.2)
                add_sig(buf, ch, t, 0.11*en, -0.15 if sub==0 else 0.15)
        idx += 1

    i0, i1, ramp = int(round(t_stop*SR)), int(round(t_resume*SR)), int(0.012*SR)
    if i0 < N:
        buf[max(0, i0-ramp):i0] *= np.linspace(1.0, 0.0, min(ramp, i0))[:, None]
        buf[i0:min(N, i1)] = 0.0
    return buf

def load_pcm(mp3):
    raw = subprocess.check_output([FFMPEG, "-v", "error", "-i", str(mp3), "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", str(SR), "-"])
    return np.frombuffer(raw, dtype=np.float32)

def main():
    tl = json.loads((OUT_DIR / "master_timeline.json").read_text(encoding="utf-8"))
    total_dur = tl["total_duration"]
    N = int(round(total_dur * SR))
    kp = tl["key_sync_points"]

    music = build_music(total_dur, kp["t_music_stop"], kp["t_bell"] + 0.12)
    sfx_buf = np.zeros((N, 2), dtype=np.float32)
    vo_buf = np.zeros((N, 2), dtype=np.float32)
    duck = np.ones(N, dtype=np.float32)

    smap = {
        "whoosh_punch": lambda: sfx_whoosh(0.20, False),
        "whoosh_up": lambda: sfx_whoosh(0.20, True),
        "paper_flip": lambda: sfx_paper_flip(0.20),
        "scissors_snip": lambda: sfx_scissors(0.15),
        "clock_tick": lambda: sfx_clock_tick(0.07),
        "ui_pop": lambda: sfx_ui_pop(0.11),
        "ui_ding": lambda: sfx_ui_ding(0.35),
        "sharp_click": lambda: sfx_sharp_click(0.13),
        "school_bell": lambda: sfx_school_bell(3.1),
    }
    for ev in tl["sfx_events"]:
        fn = smap.get(ev["type"])
        if fn: add_sig(sfx_buf, fn(), ev["time_sec"], ev.get("gain", 0.55), ev.get("pan", 0.0))

    for clip in tl["audio_clips"]:
        pcm = load_pcm(clip["file"])
        rms = np.sqrt(np.mean(pcm**2)) + 1e-6
        pcm = np.clip(pcm * (0.24 / rms), -0.94, 0.94)
        i0 = int(round(clip["t_start"] * SR))
        i1 = min(N, i0 + len(pcm))
        vo_buf[i0:i1, 0] += pcm[:i1-i0]
        vo_buf[i0:i1, 1] += pcm[:i1-i0]
        pad = int(0.10 * SR)
        duck[max(0, i0-pad):min(N, i1+pad)] = 0.55

    k = int(0.06 * SR)
    duck = np.convolve(duck, np.ones(k, dtype=np.float32)/k, mode="same")
    final = music * duck[:, None] + sfx_buf * 0.95 + vo_buf * 1.12
    fn = int(0.85 * SR)
    final[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)[:, None]
    final = np.tanh(final * 1.12) * 0.94

    wav_path = AUDIO_DIR / "c2_video_audio.wav"
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(final, -1.0, 1.0) * 32767).astype(np.int16).tobytes())

    m4a_path = AUDIO_DIR / "c2_video_audio.m4a"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(wav_path), "-c:a", "aac", "-b:a", "192k", str(m4a_path)], check=True)
    print("C2 VIDEO AUDIO READY:", m4a_path)

if __name__ == "__main__":
    main()
