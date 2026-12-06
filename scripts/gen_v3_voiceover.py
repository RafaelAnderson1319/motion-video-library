import asyncio
import json
import re
import subprocess
from pathlib import Path
import edge_tts

OUT_DIR = Path(r"C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library\brands\atelie-brincante\video_03_fechamento_grade")
AUDIO_DIR = OUT_DIR / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
FFPROBE = r"C:\Users\PICHAU\AppData\Local\Microsoft\WinGet\Links\ffprobe.exe"

VOICE = "pt-BR-ThalitaMultilingualNeural"

BEATS = [
    {
        "id": "v3_s1",
        "scene": "S1",
        "gap_before": 0.16,
        "rate": "+12%",
        "pitch": "+4Hz",
        "text": "Muita gente perguntou: por que primeiro de janeiro de dois mil e vinte e sete?",
        "highlights": ["por", "que", "janeiro", "sete?"],
    },
    {
        "id": "v3_s2",
        "scene": "S2",
        "gap_before": 0.20,
        "rate": "+12%",
        "pitch": "+4Hz",
        "text": "Porque um ano letivo inesquecível não começa em fevereiro. Ele começa no planejamento!",
        "highlights": ["inesquecível", "fevereiro.", "planejamento!"],
    },
    {
        "id": "v3_s3",
        "scene": "S3",
        "gap_before": 0.20,
        "rate": "+12%",
        "pitch": "+4Hz",
        "text": "E no primeiro dia do ano, a gente libera a nossa primeira coleção completa de estreia!",
        "highlights": ["primeira", "coleção", "estreia!"],
    },
    {
        "id": "v3_s4",
        "scene": "S4",
        "gap_before": 0.18,
        "rate": "+13%",
        "pitch": "+4Hz",
        "text": "Vai ter kit de boas-vindas, temas inéditos, e um presente especial pra quem chegar primeiro!",
        "highlights": ["boas-vindas,", "inéditos,", "presente", "especial"],
    },
    {
        "id": "v3_s5",
        "scene": "S5",
        "gap_before": 0.22,
        "rate": "+12%",
        "pitch": "+4Hz",
        "text": "E você já pode escolher com a gente: qual tema não pode faltar na sua sala em 2027?",
        "highlights": ["escolher", "tema", "sua", "2027?"],
    },
    {
        "id": "v3_s6",
        "scene": "S6",
        # Dramatic short dead silence + sharp click before CTA!
        "gap_before": 0.48,
        "rate": "+12%",
        "pitch": "+4Hz",
        "text": "Comenta aqui embaixo! Os temas mais pedidos entram direto na estreia!",
        "highlights": ["Comenta", "pedidos", "estreia!"],
    },
    {
        "id": "v3_s7",
        "scene": "S7",
        # Clean breath for bright school bell + neon 01.01.2027 ignition!
        "gap_before": 0.52,
        "rate": "+10%",
        "pitch": "+4Hz",
        "text": "A contagem regressiva já começou! Dia primeiro de janeiro, as portas se abrem!",
        "highlights": ["contagem", "começou!", "portas", "abrem!"],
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
    """Group into clean 3-word chunks that break cleanly at sentence punctuation (. ! ? :)!"""
    chunks = []
    cur = []
    for w in word_events:
        cur.append(w)
        ends_sent = w["text"].endswith((".", "!", "?", ":"))
        if len(cur) >= 3 or ends_sent:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks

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

        sc_start = 0.0 if idx == 0 else round(t_cursor, 4)
        sc_end = round(t_end + (1.75 if b["scene"] == "S7" else 0.0), 4)

        audio_clips.append({
            "id": b["id"], "scene": b["scene"], "file": mp3_path,
            "t_start": t_start, "t_end": t_end, "duration": dur, "text": b["text"]
        })

        hl_set = set(w.lower().strip(".,!?:") for w in b["highlights"])
        groups = chunk_words_smart(w_ev)
        for gi, grp in enumerate(groups):
            chunk_id = f"{b['id']}_c{gi}"
            c_start = round(t_start + grp[0]["rel_start"], 4)
            c_end = round(t_start + grp[-1]["rel_end"] + 0.14, 4)
            for wi, w in enumerate(grp):
                clean = w["text"].lower().strip(".,!?:")
                all_words.append({
                    "scene": b["scene"], "chunk_id": chunk_id,
                    "chunk_start": c_start, "chunk_end": c_end,
                    "word_idx": wi, "text": w["text"],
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
        print(f"{b['scene']}: scene [{sc_start:.2f}s -> {sc_end:.2f}s], vo [{t_start:.2f}s -> {t_end:.2f}s], words={len(w_ev)}")
        t_cursor = t_end

    for i in range(len(scenes) - 1):
        scenes[i]["t_end"] = scenes[i + 1]["t_start"]

    total_dur = round(scenes[-1]["t_end"], 2)
    sc_map = {s["scene"]: s for s in scenes}

    # --- EXACT WORD-SYNCED & SCENE-SYNCED SFX EVENTS ---
    # S1: zoom punch + 3 question bubbles
    s1 = sc_map["S1"]
    sfx_events.append({"time_sec": round(s1["t_start"] + 0.04, 3), "type": "whoosh_punch", "gain": 0.56, "pan": 0.0})
    for off, pn in [(0.65, -0.25), (1.15, 0.25), (1.65, -0.15)]:
        sfx_events.append({"time_sec": round(s1["t_voice_start"] + off, 3), "type": "ui_pop", "gain": 0.52, "pan": pn})

    # S2: cream slide + 2026->2027 flip + JAN 01 ding
    s2 = sc_map["S2"]
    sfx_events.append({"time_sec": round(s2["t_start"], 3), "type": "whoosh_up", "gain": 0.50, "pan": 0.0})
    # Find exact word "planejamento" or midpoint for flip/ding
    t_plan = s2["t_voice_start"] + 2.2
    for w in all_words:
        if w["scene"] == "S2" and "planej" in w["text"].lower():
            t_plan = w["t_start"]
            break
    t_flip_2027 = round(s2["t_voice_start"] + 0.95, 3)
    sfx_events.append({"time_sec": t_flip_2027, "type": "paper_flip", "gain": 0.65, "pan": 0.0})
    sfx_events.append({"time_sec": round(t_plan, 3), "type": "ui_ding", "gain": 0.52, "pan": 0.0})

    # S3: sealed box drop + glow riser
    s3 = sc_map["S3"]
    sfx_events.append({"time_sec": round(s3["t_start"], 3), "type": "whoosh_punch", "gain": 0.54, "pan": 0.0})
    sfx_events.append({"time_sec": round(s3["t_start"] + 0.26, 3), "type": "tape_pop", "gain": 0.72, "pan": 0.0})
    sfx_events.append({"time_sec": round(s3["t_voice_start"] + 1.35, 3), "type": "riser_reveal", "gain": 0.45, "pan": 0.0})

    # S4: 3 beat-synced spoiler cards tied to exact words!
    s4 = sc_map["S4"]
    sfx_events.append({"time_sec": round(s4["t_start"], 3), "type": "whoosh_up", "gain": 0.50, "pan": 0.0})
    s4_times = {}
    for w in all_words:
        if w["scene"] == "S4":
            low = w["text"].lower()
            if ("kit" in low or "boas" in low) and "kit" not in s4_times:
                s4_times["kit"] = w["t_start"]
            elif ("temas" in low or "inéd" in low) and "temas" not in s4_times:
                s4_times["temas"] = w["t_start"]
            elif "presente" in low and "presente" not in s4_times:
                s4_times["presente"] = w["t_start"]
    t_c1 = round(s4_times.get("kit", s4["t_voice_start"] + 0.25), 3)
    t_c2 = round(s4_times.get("temas", s4["t_voice_start"] + 1.45), 3)
    t_c3 = round(s4_times.get("presente", s4["t_voice_start"] + 2.55), 3)
    sfx_events.append({"time_sec": t_c1, "type": "ui_pop", "gain": 0.62, "pan": -0.2})
    sfx_events.append({"time_sec": t_c2, "type": "ui_pop", "gain": 0.62, "pan": 0.2})
    sfx_events.append({"time_sec": t_c3, "type": "ui_ding", "gain": 0.60, "pan": 0.0})

    # S5: carousel ticks + cursor click on "Seu tema..."
    s5 = sc_map["S5"]
    sfx_events.append({"time_sec": round(s5["t_start"], 3), "type": "whoosh_punch", "gain": 0.52, "pan": 0.0})
    for k in range(4):
        sfx_events.append({"time_sec": round(s5["t_voice_start"] + 0.40 + k * 0.45, 3), "type": "ui_pop", "gain": 0.34, "pan": (-0.15 if k % 2 == 0 else 0.15)})
    t_s5_click = round(s5["t_voice_end"] - 0.55, 3)
    sfx_events.append({"time_sec": t_s5_click, "type": "sharp_click", "gain": 0.60, "pan": 0.0})

    # S6: DEAD MUSIC STOP + ONE RAZOR-SHARP CLICK + typing pops!
    s6 = sc_map["S6"]
    t_music_stop = round(s6["t_start"] + 0.04, 3)
    t_sharp_click = round(s6["t_start"] + 0.22, 3)
    sfx_events.append({"time_sec": t_sharp_click, "type": "sharp_click", "gain": 0.90, "pan": 0.0})
    for k in range(4):
        sfx_events.append({"time_sec": round(s6["t_voice_start"] + 0.25 + k * 0.16, 3), "type": "ui_pop", "gain": 0.32, "pan": 0.0})

    # S7: Finale — school bell + card flip + neon ignition!
    s7 = sc_map["S7"]
    t_bell = round(s7["t_start"] + 0.08, 3)
    t_neon_on = round(s7["t_start"] + 0.34, 3)
    sfx_events.append({"time_sec": round(s7["t_start"], 3), "type": "paper_flip", "gain": 0.52, "pan": 0.0})
    sfx_events.append({"time_sec": t_bell, "type": "school_bell", "gain": 0.48, "pan": 0.0})

    timeline = {
        "version": "video_03_por_que_2027",
        "voice": VOICE, "fps": 30, "width": 720, "height": 1280,
        "total_duration": total_dur,
        "key_sync_points": {
            "t_flip_2027": t_flip_2027,
            "t_plan": round(t_plan, 3),
            "s4_cards": {"kit": t_c1, "temas": t_c2, "presente": t_c3},
            "t_s5_click": t_s5_click,
            "t_music_stop": t_music_stop,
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
    print(f"V3 TOTAL: {total_dur}s | Scenes: {len(scenes)} | Words: {len(all_words)} | SFX: {len(sfx_events)}")
    print("SYNC POINTS:", json.dumps(timeline["key_sync_points"], indent=2))

asyncio.run(main())
