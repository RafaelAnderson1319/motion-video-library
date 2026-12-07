import asyncio
import json
import re
import subprocess
from pathlib import Path
import edge_tts

OUT_DIR = Path(r"C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library\brands\atelie-brincante\grade_02_carrosseis\carrossel_02\video")
AUDIO_DIR = OUT_DIR / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
FFPROBE = r"C:\Users\PICHAU\AppData\Local\Microsoft\WinGet\Links\ffprobe.exe"

VOICE = "pt-BR-ThalitaMultilingualNeural"

BEATS = [
    {
        "id": "c2_s1",
        "scene": "S1",
        "gap_before": 0.16,
        "rate": "+12%",
        "pitch": "+3Hz",
        "text": "Domingo, onze e quarenta e sete da noite. Só vou terminar esse mural rapidinho!",
        "highlights": ["Domingo,", "sete", "mural", "rapidinho!"],
    },
    {
        "id": "c2_s2",
        "scene": "S2",
        "gap_before": 0.22,
        "rate": "+13%",
        "pitch": "+4Hz",
        "text": "Corta pra duas e quinze da manhã: quatro horas recortando do zero, fita grudada no dedo e quase nada pronto!",
        "highlights": ["duas", "quinze", "quatro", "recortando", "pronto!"],
    },
    {
        "id": "c2_s3",
        "scene": "S3",
        "gap_before": 0.22,
        "rate": "+12%",
        "pitch": "+4Hz",
        "text": "Agora imagina em dois mil e vinte e sete: você baixa, imprime e monta em quinze minutos, com o painel pronto na parede!",
        "highlights": ["baixa,", "imprime", "quinze", "minutos,", "painel"],
    },
    {
        "id": "c2_s4",
        "scene": "S4",
        # Clean dead silence + one sharp click before punchline!
        "gap_before": 0.46,
        "rate": "+10%",
        "pitch": "+4Hz",
        "text": "Seu domingo merece descanso. E a sua sala merece encanto!",
        "highlights": ["descanso.", "encanto!"],
    },
    {
        "id": "c2_s5",
        "scene": "S5",
        # Bright school bell + neon 01.01.2027 ignition!
        "gap_before": 0.50,
        "rate": "+11%",
        "pitch": "+4Hz",
        "text": "Primeiro de janeiro de dois mil e vinte e sete! Manda esse vídeo pra amiga professora que vive isso todo domingo!",
        "highlights": ["janeiro", "sete!", "Manda", "professora"],
    },
]

async def synth_beat(beat):
    out_mp3 = AUDIO_DIR / f"{beat['id']}.mp3"
    comm = edge_tts.Communicate(beat["text"], VOICE, rate=beat["rate"], pitch=beat["pitch"], boundary="WordBoundary")
    word_events = []
    with open(out_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                word_events.append({
                    "text": chunk["text"],
                    "rel_start": round(chunk["offset"] / 1e7, 4),
                    "rel_end": round((chunk["offset"] + chunk["duration"]) / 1e7, 4),
                })

    dur = float(subprocess.check_output([
        FFPROBE, "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(out_mp3)
    ]).decode().strip())

    if not word_events:
        tokens = beat["text"].split()
        weights = [max(2, len(re.sub(r"[^\w]", "", w))) + (2.5 if w.endswith((",", ".", "!", "?")) else 0) for w in tokens]
        total_w = sum(weights)
        usable = max(0.2, dur - 0.12)
        cur = 0.04
        for tok, wt in zip(tokens, weights):
            wd = usable * (wt / total_w)
            word_events.append({"text": tok, "rel_start": round(cur, 4), "rel_end": round(cur + wd, 4)})
            cur += wd

    return str(out_mp3), round(dur, 4), word_events

def chunk_words_smart(word_events):
    chunks, cur = [], []
    for w in word_events:
        cur.append(w)
        if len(cur) >= 3 or w["text"].endswith((".", "!", "?", ":")):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks

async def main():
    t_cursor = 0.0
    scenes, all_words, audio_clips, sfx_events = [], [], [], []

    for idx, b in enumerate(BEATS):
        mp3_path, dur, w_ev = await synth_beat(b)
        t_start = round(t_cursor + b["gap_before"], 4)
        t_end = round(t_start + dur, 4)
        sc_start = 0.0 if idx == 0 else round(t_cursor, 4)
        sc_end = round(t_end + (1.65 if b["scene"] == "S5" else 0.0), 4)

        audio_clips.append({
            "id": b["id"], "scene": b["scene"], "file": mp3_path,
            "t_start": t_start, "t_end": t_end, "duration": dur, "text": b["text"]
        })

        hl_set = set(w.lower().strip(".,!?:") for w in b["highlights"])
        for gi, grp in enumerate(chunk_words_smart(w_ev)):
            cid = f"{b['id']}_c{gi}"
            c_start = round(t_start + grp[0]["rel_start"], 4)
            c_end = round(t_start + grp[-1]["rel_end"] + 0.14, 4)
            for wi, w in enumerate(grp):
                clean = w["text"].lower().strip(".,!?:")
                all_words.append({
                    "scene": b["scene"], "chunk_id": cid,
                    "chunk_start": c_start, "chunk_end": c_end,
                    "word_idx": wi, "text": w["text"],
                    "t_start": round(t_start + w["rel_start"], 4),
                    "t_end": round(t_start + w["rel_end"], 4),
                    "highlight": clean in hl_set,
                })

        scenes.append({
            "scene": b["scene"], "id": b["id"],
            "t_start": sc_start, "t_voice_start": t_start,
            "t_voice_end": t_end, "t_end": sc_end, "word_count": len(w_ev)
        })
        print(f"{b['scene']}: scene [{sc_start:.2f}s -> {sc_end:.2f}s], vo [{t_start:.2f}s -> {t_end:.2f}s], words={len(w_ev)}")
        t_cursor = t_end

    for i in range(len(scenes) - 1):
        scenes[i]["t_end"] = scenes[i + 1]["t_start"]

    total_dur = round(scenes[-1]["t_end"], 2)
    sc = {s["scene"]: s for s in scenes}

    # --- EXACT SYNCED SFX EVENTS ---
    # S1: Night desk + scissors snips synced to character arm snip!
    s1 = sc["S1"]
    t_snip1 = round(s1["t_voice_start"] + 1.65, 3)
    t_snip2 = round(s1["t_voice_start"] + 2.75, 3)
    sfx_events.append({"time_sec": 0.04, "type": "whoosh_punch", "gain": 0.52, "pan": 0.0})
    sfx_events.append({"time_sec": t_snip1, "type": "scissors_snip", "gain": 0.60, "pan": 0.18})
    sfx_events.append({"time_sec": t_snip2, "type": "scissors_snip", "gain": 0.58, "pan": 0.18})

    # S2: Whip slide -> rapid clock ticks -> cartoon panic paper chaos!
    s2 = sc["S2"]
    sfx_events.append({"time_sec": round(s2["t_start"], 3), "type": "whoosh_up", "gain": 0.55, "pan": 0.0})
    for k in range(4):
        sfx_events.append({"time_sec": round(s2["t_start"] + 0.18 + k * 0.22, 3), "type": "clock_tick", "gain": 0.55, "pan": 0.0})
    sfx_events.append({"time_sec": round(s2["t_voice_start"] + 1.45, 3), "type": "paper_flip", "gain": 0.56, "pan": -0.25})
    sfx_events.append({"time_sec": round(s2["t_voice_start"] + 2.45, 3), "type": "paper_flip", "gain": 0.52, "pan": 0.25})
    sfx_events.append({"time_sec": round(s2["t_voice_start"] + 3.45, 3), "type": "scissors_snip", "gain": 0.50, "pan": -0.15})

    # S3: Whip to burgundy + exact word pops on "baixa", "imprime", "quinze"!
    s3 = sc["S3"]
    sfx_events.append({"time_sec": round(s3["t_start"], 3), "type": "whoosh_punch", "gain": 0.55, "pan": 0.0})
    s3_times = {}
    for w in all_words:
        if w["scene"] == "S3":
            low = w["text"].lower()
            if "baixa" in low and "baixa" not in s3_times: s3_times["baixa"] = w["t_start"]
            elif "imprim" in low and "imprime" not in s3_times: s3_times["imprime"] = w["t_start"]
            elif "quinze" in low and "quinze" not in s3_times: s3_times["quinze"] = w["t_start"]
            elif "painel" in low and "painel" not in s3_times: s3_times["painel"] = w["t_start"]
    for key, tp, pn in [("baixa", "ui_pop", -0.2), ("imprime", "ui_pop", 0.2), ("quinze", "ui_ding", 0.0), ("painel", "paper_flip", 0.15)]:
        t_ev = round(s3_times.get(key, s3["t_voice_start"] + 2.0), 3)
        sfx_events.append({"time_sec": t_ev, "type": tp, "gain": 0.60, "pan": pn})

    # S4: DEAD MUSIC STOP + ONE SHARP CLICK!
    s4 = sc["S4"]
    t_music_stop = round(s4["t_start"] + 0.04, 3)
    t_sharp_click = round(s4["t_start"] + 0.20, 3)
    sfx_events.append({"time_sec": t_sharp_click, "type": "sharp_click", "gain": 0.90, "pan": 0.0})

    # S5: Finale — school bell + card flip + neon ignition + CTA pop!
    s5 = sc["S5"]
    t_bell = round(s5["t_start"] + 0.08, 3)
    t_neon_on = round(s5["t_start"] + 0.34, 3)
    t_cta = round(s5["t_voice_start"] + 2.55, 3)
    for w in all_words:
        if w["scene"] == "S5" and "manda" in w["text"].lower():
            t_cta = round(w["t_start"], 3)
            break
    sfx_events.append({"time_sec": round(s5["t_start"], 3), "type": "paper_flip", "gain": 0.52, "pan": 0.0})
    sfx_events.append({"time_sec": t_bell, "type": "school_bell", "gain": 0.48, "pan": 0.0})
    sfx_events.append({"time_sec": t_cta, "type": "ui_pop", "gain": 0.58, "pan": 0.0})

    timeline = {
        "version": "carrossel_02_video_profe",
        "voice": VOICE, "fps": 30, "width": 720, "height": 1280,
        "total_duration": total_dur,
        "key_sync_points": {
            "t_snip1": t_snip1, "t_snip2": t_snip2,
            "s3_times": {k: round(v, 3) for k, v in s3_times.items()},
            "t_music_stop": t_music_stop, "t_sharp_click": t_sharp_click,
            "t_bell": t_bell, "t_neon_on": t_neon_on, "t_cta": t_cta,
        },
        "scenes": scenes, "audio_clips": audio_clips,
        "words": all_words, "sfx_events": sorted(sfx_events, key=lambda x: x["time_sec"]),
    }
    (OUT_DIR / "master_timeline.json").write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"C2 VIDEO TOTAL: {total_dur}s | Scenes: {len(scenes)} | Words: {len(all_words)} | SFX: {len(sfx_events)}")

asyncio.run(main())
