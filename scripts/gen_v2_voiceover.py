import asyncio
import json
import re
import subprocess
from pathlib import Path
import edge_tts

OUT_DIR = Path(r"C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library\brands\atelie-brincante\teaser_2027_v2")
AUDIO_DIR = OUT_DIR / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
FFPROBE = r"C:\Users\PICHAU\AppData\Local\Microsoft\WinGet\Links\ffprobe.exe"

# Lively, bright, confident Brazilian Portuguese female voice
VOICE = "pt-BR-ThalitaMultilingualNeural"

BEATS = [
    {
        "id": "b1_empty_wall",
        "scene": "S1",
        "gap_before": 0.20,
        "rate": "+12%",
        "pitch": "+3Hz",
        "text": "Olha essa parede vazia na sua sala!",
        "highlights": ["parede", "vazia"],
    },
    {
        "id": "b2_pain",
        "scene": "S2",
        "gap_before": 0.22,
        "rate": "+13%",
        "pitch": "+3Hz",
        "text": "Cansou de virar a madrugada recortando tudo do zero?",
        "highlights": ["madrugada", "recortando", "zero?"],
    },
    {
        "id": "b3_imagine",
        "scene": "S3",
        "gap_before": 0.22,
        "rate": "+12%",
        "pitch": "+4Hz",
        "text": "Imagina transformar a sua sala em minutos!",
        "highlights": ["transformar", "minutos!"],
    },
    {
        "id": "b4_features",
        "scene": "S4",
        "gap_before": 0.18,
        "rate": "+12%",
        "pitch": "+4Hz",
        "text": "Com calendários, painéis e atividades prontinhos pra encantar!",
        "highlights": ["calendários,", "painéis", "atividades", "encantar!"],
    },
    {
        "id": "b5_alive",
        "scene": "S5",
        "gap_before": 0.22,
        "rate": "+12%",
        "pitch": "+4Hz",
        "text": "Cada detalhe ganha vida na sua parede!",
        "highlights": ["ganha", "vida"],
    },
    {
        "id": "b6_months",
        "scene": "S6",
        "gap_before": 0.22,
        "rate": "+13%",
        "pitch": "+3Hz",
        "text": "Os meses já estão correndo, e algo incrível tá chegando!",
        "highlights": ["correndo,", "incrível", "chegando!"],
    },
    {
        "id": "b7a_who",
        "scene": "S7A",
        "gap_before": 0.25,
        "rate": "+6%",
        "pitch": "+2Hz",
        "text": "Mas... que perfil é esse?",
        "highlights": ["perfil", "esse?"],
    },
    {
        "id": "b7b_secret",
        "scene": "S7B",
        # Extra 0.58s pause for dramatic DEAD SILENCE + calendar wipe + SHARP CLICK!
        "gap_before": 0.62,
        "rate": "+12%",
        "pitch": "+4Hz",
        "text": "Calma! Ainda é segredo. Só marca no calendário!",
        "highlights": ["Calma!", "segredo.", "calendário!"],
    },
    {
        "id": "b8_finale",
        "scene": "S8",
        # 0.55s pause for bright school bell + neon 01.01.2027 ignition!
        "gap_before": 0.58,
        "rate": "+10%",
        "pitch": "+4Hz",
        "text": "Primeiro de janeiro de dois mil e vinte e sete! A sua sala nunca mais vai ser a mesma!",
        "highlights": ["janeiro", "sete!", "nunca", "mesma!"],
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

    # If a multilingual voice doesn't emit WordBoundary, distribute words proportionally by character weight
    if not word_events:
        tokens = beat["text"].split()
        weights = [max(2, len(re.sub(r"[^\w]", "", w))) + (2.5 if w.endswith((",", ".", "!", "?", "...")) else 0) for w in tokens]
        total_w = sum(weights)
        usable = max(0.2, dur - 0.14)
        cur = 0.05
        for tok, wt in zip(tokens, weights):
            wd = usable * (wt / total_w)
            word_events.append({"text": tok, "rel_start": round(cur, 4), "rel_end": round(cur + wd, 4)})
            cur += wd

    return str(out_mp3), round(dur, 4), word_events

async def main():
    t_cursor = 0.0
    scenes = []
    all_words = []
    audio_clips = []
    sfx_events = []

    for idx, b in enumerate(BEATS):
        mp3_path, dur, w_ev = await synth_beat(b)
        t_start = round(t_cursor + b["gap_before"], 4)
        t_end = round(t_start + dur, 4)

        # Scene starts cleanly slightly before voice or on beat boundary
        sc_start = 0.0 if idx == 0 else round(t_cursor, 4)
        sc_end = round(t_end + (1.60 if b["scene"] == "S8" else 0.0), 4)

        audio_clips.append({
            "id": b["id"], "scene": b["scene"], "file": mp3_path,
            "t_start": t_start, "t_end": t_end, "duration": dur, "text": b["text"]
        })

        # Group words into punchy 3-4 word kinetic subtitle chunks!
        hl_set = set(w.lower().strip(".,!?") for w in b["highlights"])
        chunk_size = 3
        for ci in range(0, len(w_ev), chunk_size):
            grp = w_ev[ci:ci + chunk_size]
            chunk_id = f"{b['id']}_c{ci // chunk_size}"
            c_start = round(t_start + grp[0]["rel_start"], 4)
            c_end = round(t_start + grp[-1]["rel_end"] + 0.14, 4)
            for wi, w in enumerate(grp):
                clean = w["text"].lower().strip(".,!?")
                all_words.append({
                    "scene": b["scene"],
                    "chunk_id": chunk_id,
                    "chunk_start": c_start,
                    "chunk_end": c_end,
                    "word_idx": wi,
                    "text": w["text"],
                    "t_start": round(t_start + w["rel_start"], 4),
                    "t_end": round(t_start + w["rel_end"], 4),
                    "highlight": clean in hl_set,
                })

        scenes.append({
            "scene": b["scene"], "id": b["id"],
            "t_start": sc_start, "t_voice_start": t_start,
            "t_voice_end": t_end, "t_end": sc_end,
            "word_count": len(w_ev),
        })
        print(f"{b['scene']} ({b['id']}): scene [{sc_start:.2f}s -> {sc_end:.2f}s], vo [{t_start:.2f}s -> {t_end:.2f}s], words={len(w_ev)} (native={len(w_ev)>0})")
        t_cursor = t_end

    # Close scene end boundaries flush against next scene start (zero gaps!)
    for i in range(len(scenes) - 1):
        scenes[i]["t_end"] = scenes[i + 1]["t_start"]

    total_dur = round(scenes[-1]["t_end"], 2)
    sc_map = {s["scene"]: s for s in scenes}

    # --- EXACT SINGLE-SOURCE-OF-TRUTH SFX EVENTS (locked to exact animation/word timestamps!) ---
    # S1: Punch intro + calendar flip + tape stick + neon ignite
    s1 = sc_map["S1"]
    sfx_events.append({"time_sec": round(s1["t_start"] + 0.04, 3), "type": "whoosh_punch", "gain": 0.55, "pan": 0.0, "label": "S1 intro snap"})
    sfx_events.append({"time_sec": round(s1["t_voice_start"] + 0.65, 3), "type": "paper_flip", "gain": 0.65, "pan": -0.1, "label": "S1 calendar 3D flip"})
    sfx_events.append({"time_sec": round(s1["t_voice_start"] + 1.15, 3), "type": "tape_pop", "gain": 0.68, "pan": 0.0, "label": "S1 calendar sticks to wall"})

    # S2: Whip transition + scissors snips + 3 pill drops
    s2 = sc_map["S2"]
    sfx_events.append({"time_sec": round(s2["t_start"], 3), "type": "whoosh_up", "gain": 0.52, "pan": 0.0, "label": "S2 slide transition"})
    sfx_events.append({"time_sec": round(s2["t_voice_start"] + 0.35, 3), "type": "scissors_snip", "gain": 0.58, "pan": -0.2, "label": "S2 snip 1"})
    sfx_events.append({"time_sec": round(s2["t_voice_start"] + 1.05, 3), "type": "scissors_snip", "gain": 0.55, "pan": 0.2, "label": "S2 snip 2"})
    sfx_events.append({"time_sec": round(s2["t_voice_start"] + 1.65, 3), "type": "ui_pop", "gain": 0.52, "pan": -0.15, "label": "S2 pill 1"})
    sfx_events.append({"time_sec": round(s2["t_voice_start"] + 2.05, 3), "type": "ui_pop", "gain": 0.52, "pan": 0.15, "label": "S2 pill 2"})
    sfx_events.append({"time_sec": round(s2["t_voice_start"] + 2.45, 3), "type": "ui_pop", "gain": 0.56, "pan": 0.0, "label": "S2 pill 3"})

    # S3: Eye blink + transformation pop
    s3 = sc_map["S3"]
    sfx_events.append({"time_sec": round(s3["t_start"], 3), "type": "whoosh_punch", "gain": 0.55, "pan": 0.0, "label": "S3 burgundy cut"})
    sfx_events.append({"time_sec": round(s3["t_voice_start"] + 0.55, 3), "type": "ui_ding", "gain": 0.45, "pan": 0.0, "label": "S3 eye focus"})

    # S4: Find exact spoken timestamps for "calendários", "painéis", "atividades" so pops hit ON THE EXACT WORD!
    s4 = sc_map["S4"]
    sfx_events.append({"time_sec": round(s4["t_start"], 3), "type": "whoosh_up", "gain": 0.50, "pan": 0.0, "label": "S4 cream cut"})
    feature_times = {}
    for w in all_words:
        if w["scene"] == "S4":
            low = w["text"].lower()
            if "calend" in low and "calendarios" not in feature_times:
                feature_times["calendarios"] = w["t_start"]
            elif "pain" in low and "paineis" not in feature_times:
                feature_times["paineis"] = w["t_start"]
            elif "ativid" in low and "atividades" not in feature_times:
                feature_times["atividades"] = w["t_start"]
    for key, pn in [("calendarios", -0.25), ("paineis", 0.25), ("atividades", 0.0)]:
        ft = feature_times.get(key, round(s4["t_voice_start"] + 0.6, 3))
        sfx_events.append({"time_sec": round(ft, 3), "type": "ui_pop", "gain": 0.62, "pan": pn, "label": f"S4 word pop: {key}"})

    # S5: Wall panel burst + pieces assembling
    s5 = sc_map["S5"]
    sfx_events.append({"time_sec": round(s5["t_start"], 3), "type": "whoosh_punch", "gain": 0.55, "pan": 0.0, "label": "S5 panel cut"})
    for off, pn in [(0.25, -0.25), (0.55, 0.25), (0.85, -0.15), (1.15, 0.15)]:
        sfx_events.append({"time_sec": round(s5["t_voice_start"] + off, 3), "type": "paper_flip", "gain": 0.42, "pan": pn, "label": "S5 piece land"})

    # S6: Rapid calendar cascade + swirl reveal blurred logo
    s6 = sc_map["S6"]
    sfx_events.append({"time_sec": round(s6["t_start"], 3), "type": "whoosh_punch", "gain": 0.52, "pan": 0.0, "label": "S6 cascade start"})
    for k in range(6):
        sfx_events.append({"time_sec": round(s6["t_start"] + 0.18 + k * 0.22, 3), "type": "paper_flip", "gain": 0.44, "pan": (-0.28 if k % 2 == 0 else 0.28), "label": f"S6 flip {k+1}"})
    sfx_events.append({"time_sec": round(s6["t_start"] + 1.55, 3), "type": "riser_reveal", "gain": 0.55, "pan": 0.0, "label": "S6 blurred logo reveal"})

    # S7A -> S7B: EXACT HARD MUSIC STOP + CALENDAR WIPE + ONE RAZOR-SHARP CLICK!
    s7b = sc_map["S7B"]
    t_music_stop = round(s7b["t_start"] + 0.10, 3)
    t_wipe_start = round(s7b["t_start"] + 0.02, 3)
    t_sharp_click = round(s7b["t_start"] + 0.26, 3)
    sfx_events.append({"time_sec": t_wipe_start, "type": "paper_wipe", "gain": 0.65, "pan": 0.0, "label": "S7 giant calendar wipe"})
    sfx_events.append({"time_sec": t_sharp_click, "type": "sharp_click", "gain": 0.92, "pan": 0.0, "label": "S7 ONE SHARP CLICK"})

    # S8: Finale — bright school bell + crisp card flip + neon ignition!
    s8 = sc_map["S8"]
    t_bell = round(s8["t_start"] + 0.08, 3)
    t_neon_on = round(s8["t_start"] + 0.35, 3)
    sfx_events.append({"time_sec": round(s8["t_start"], 3), "type": "paper_flip", "gain": 0.52, "pan": 0.0, "label": "S8 date card flip"})
    sfx_events.append({"time_sec": t_bell, "type": "school_bell", "gain": 0.46, "pan": 0.0, "label": "S8 school bell"})

    timeline = {
        "version": "v2",
        "voice": VOICE,
        "fps": 30,
        "width": 720,
        "height": 1280,
        "total_duration": total_dur,
        "key_sync_points": {
            "s4_feature_times": feature_times,
            "t_music_stop": t_music_stop,
            "t_wipe_start": t_wipe_start,
            "t_sharp_click": t_sharp_click,
            "t_bell": t_bell,
            "t_neon_on": t_neon_on,
        },
        "scenes": scenes,
        "audio_clips": audio_clips,
        "words": all_words,
        "sfx_events": sorted(sfx_events, key=lambda x: x["time_sec"]),
    }
    (OUT_DIR / "master_timeline.json").write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"TOTAL DURATION: {total_dur}s | Scenes: {len(scenes)} | Words: {len(all_words)} | SFX: {len(sfx_events)}")
    print("KEY SYNC POINTS:", json.dumps(timeline["key_sync_points"], indent=2))

asyncio.run(main())
