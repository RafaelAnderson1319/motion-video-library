import json
import os
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

UPLOAD_DIR = Path(r"C:\Users\PICHAU\.gemini\antigravity\brain\e9c87a7e-4107-4fbd-a3c6-d183e99bc88a\.user_uploaded")
OUT_ROOT = Path(r"C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library")
SHEETS_DIR = OUT_ROOT / "analysis" / "contact_sheets"
TELEMETRY_DIR = OUT_ROOT / "analysis" / "telemetry"
SHEETS_DIR.mkdir(parents=True, exist_ok=True)
TELEMETRY_DIR.mkdir(parents=True, exist_ok=True)

VIDEOS = [
    ("V01_coding_clave", "media_1796344060939_a06d015f.mp4", 4),
    ("V02_visual_vocabulary", "media_1796344060941_81bb7fac.mp4", 4),
    ("V03_ninety_days_brand", "media_1796344060942_222128fb.mp4", 3),
    ("V04_arianet_speed", "media_1796344060944_57fd34e7.mp4", 5),
    ("V05_miracle_studios", "media_1796344060944_b937da05.mp4", 5),
    ("V06_motion_design_purple", "media_1796344060944_fcac8b53.mp4", 4),
]

def rgb_to_hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(int(rgb[0]), int(rgb[1]), int(rgb[2]))

def extract_palette(img: Image.Image, n_colors=6):
    small = img.resize((90, 160)).convert("RGB")
    q = small.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT)
    palette = q.getpalette()
    counts = sorted(q.getcolors(), reverse=True)
    total = sum(c for c, _ in counts)
    res = []
    for count, idx in counts[:n_colors]:
        rgb = (palette[idx*3], palette[idx*3+1], palette[idx*3+2])
        res.append({"hex": rgb_to_hex(rgb), "pct": round(count / total * 100, 1)})
    return res

def process_video(vid_id, filename, sample_fps):
    src = UPLOAD_DIR / filename
    out_sheet_dir = SHEETS_DIR / vid_id
    out_sheet_dir.mkdir(parents=True, exist_ok=True)

    # Probe exact specs
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,nb_frames,duration",
        "-of", "json", str(src)
    ]).decode("utf-8")
    vinfo = json.loads(probe)["streams"][0]
    src_fps = eval(vinfo["r_frame_rate"])

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(src),
            "-vf", f"fps={sample_fps}",
            str(tmp_path / "frame_%04d.png")
        ], check=True)

        frames = sorted(tmp_path.glob("frame_*.png"))
        telemetry_frames = []
        prev_arr = None

        cols, rows = 6, 5
        per_sheet = cols * rows
        tile_w, tile_h = 240, 426
        bar_h = 26

        sheets_saved = []

        for sheet_idx in range(0, len(frames), per_sheet):
            chunk = frames[sheet_idx:sheet_idx + per_sheet]
            actual_rows = (len(chunk) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * tile_w, actual_rows * (tile_h + bar_h)), (18, 18, 18))
            draw = ImageDraw.Draw(sheet)

            for i, fpath in enumerate(chunk):
                g_idx = sheet_idx + i
                t_sec = round(g_idx / sample_fps, 2)
                orig_frame = int(round(t_sec * src_fps))

                img = Image.open(fpath).convert("RGB")
                arr = np.asarray(img.resize((72, 128)), dtype=np.float32)
                diff = 0.0 if prev_arr is None else float(np.mean(np.abs(arr - prev_arr)))
                brightness = float(np.mean(arr))
                prev_arr = arr

                palette = extract_palette(img, 6)
                telemetry_frames.append({
                    "sample_idx": g_idx,
                    "time_sec": t_sec,
                    "orig_frame": orig_frame,
                    "diff_from_prev": round(diff, 2),
                    "brightness": round(brightness, 1),
                    "top_colors": palette,
                })

                thumb = img.resize((tile_w, tile_h), Image.Resampling.LANCZOS)
                r = i // cols
                c = i % cols
                x0 = c * tile_w
                y0 = r * (tile_h + bar_h)
                draw.rectangle([x0, y0, x0 + tile_w, y0 + bar_h], fill=(15, 15, 15))
                label = f"t={t_sec:05.2f}s | f={orig_frame:04d} | d={diff:.0f}"
                draw.text((x0 + 6, y0 + 6), label, fill=(240, 240, 240))
                sheet.paste(thumb, (x0, y0 + bar_h))

            sheet_file = out_sheet_dir / f"sheet_{sheet_idx//per_sheet + 1:02d}.jpg"
            sheet.save(sheet_file, quality=88)
            sheets_saved.append(str(sheet_file))

        # Detect likely scene transitions (peaks in diff)
        cuts = [
            {"time_sec": f["time_sec"], "orig_frame": f["orig_frame"], "diff": f["diff_from_prev"]}
            for f in telemetry_frames if f["diff_from_prev"] >= 22.0
        ]

        # Global color summary
        all_hex = {}
        for f in telemetry_frames:
            for c in f["top_colors"][:4]:
                all_hex[c["hex"]] = all_hex.get(c["hex"], 0) + c["pct"]
        top_global = sorted(all_hex.items(), key=lambda x: x[1], reverse=True)[:15]

        out_json = {
            "video_id": vid_id,
            "source_file": str(src),
            "width": int(vinfo["width"]),
            "height": int(vinfo["height"]),
            "fps": src_fps,
            "duration_sec": round(float(vinfo["duration"]), 2),
            "total_frames": int(vinfo["nb_frames"]),
            "sample_fps": sample_fps,
            "sheets": sheets_saved,
            "detected_cuts": cuts,
            "global_dominant_colors": [{"hex": h, "score": round(s, 1)} for h, s in top_global],
            "frames": telemetry_frames,
        }
        (TELEMETRY_DIR / f"{vid_id}.json").write_text(json.dumps(out_json, indent=2), encoding="utf-8")
        print(f"OK {vid_id}: {len(frames)} samples -> {len(sheets_saved)} sheets, {len(cuts)} major transitions")

if __name__ == "__main__":
    for vid_id, fname, fps in VIDEOS:
        process_video(vid_id, fname, fps)
