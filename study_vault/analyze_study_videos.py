"""Deep forensic study extractor for Professor Of How, Jared Owen, and Zack D Films videos.
Extracts:
1. Cleaned timestamped transcripts + silent pause/beat markers ("kab rukna he").
2. Scene-cut pacing profiles via FFmpeg scene threshold.
3. Crisp multi-shot JPEG contact sheets across openings, mid-sections, cutouts & climaxes.
"""
import json
import os
import re
import subprocess

VID_DIR = "/Users/mrakash/Desktop/CATELL/study_vault/videos"
SHEET_DIR = "/Users/mrakash/Desktop/CATELL/study_vault/sheets"
os.makedirs(SHEET_DIR, exist_ok=True)


def parse_vtt_clean(vtt_path):
    if not os.path.exists(vtt_path):
        return [], []
    raw = open(vtt_path, encoding="utf-8", errors="ignore").read()
    blocks = re.split(r"\n\s*\n", raw)
    cues = []
    ts_re = re.compile(r"(\d+:\d+:\d+\.\d+)\s*-->\s*(\d+:\d+:\d+\.\d+)")

    def to_s(ts):
        h, m, s = ts.split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)

    seen_last = ""
    for b in blocks:
        m = ts_re.search(b)
        if not m:
            continue
        t0, t1 = to_s(m.group(1)), to_s(m.group(2))
        if t1 - t0 < 0.25:
            continue
        lines = [re.sub(r"<[^>]+>", "", ln).strip() for ln in b.splitlines()[1:] if "-->" not in ln]
        txt = " ".join(ln for ln in lines if ln).strip()
        if not txt or txt == seen_last:
            continue
        # Handle YouTube rolling caption overlap
        if cues and txt.startswith(cues[-1]["text"][:20]):
            cues[-1]["text"] = txt
            cues[-1]["end"] = t1
        else:
            cues.append({"start": round(t0, 2), "end": round(t1, 2), "text": txt})
        seen_last = txt

    pauses = []
    for i in range(1, len(cues)):
        gap = cues[i]["start"] - cues[i - 1]["end"]
        if gap >= 0.45:
            pauses.append({
                "at": cues[i - 1]["end"],
                "gap": round(gap, 2),
                "before": cues[i - 1]["text"][-70:],
                "after": cues[i]["text"][:70],
            })
    return cues, pauses


def get_duration(mp4_path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mp4_path],
        capture_output=True, text=True
    )
    try:
        return float(r.stdout.strip())
    except Exception:
        return 0.0


def detect_cuts(mp4_path, max_sec=300, thresh=0.26):
    """Detect real cut timestamps in the first max_sec of video to measure shot-length grammar."""
    cmd = [
        "ffmpeg", "-v", "info", "-t", str(max_sec), "-i", mp4_path,
        "-vf", f"fps=4,select='gt(scene,{thresh})',showinfo",
        "-f", "null", "-"
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    times = [0.0]
    for m in re.finditer(r"pts_time:([0-9.]+)", r.stderr):
        t = float(m.group(1))
        if t - times[-1] >= 0.5:
            times.append(round(t, 2))
    return times


def make_grid(mp4_path, out_jpg, start_s, dur_s, fps_expr, cols=5, rows=4, w=384, h=216):
    cmd = [
        "ffmpeg", "-v", "error", "-y", "-ss", str(start_s), "-t", str(dur_s),
        "-i", mp4_path,
        "-vf", f"{fps_expr},scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,tile={cols}x{rows}",
        "-frames:v", "1", out_jpg
    ]
    subprocess.run(cmd, check=False)


def main():
    report = {}
    files = sorted(f for f in os.listdir(VID_DIR) if f.endswith(".mp4") and ".f" not in f)
    for fn in files:
        vid = fn[:-4]
        mp4 = os.path.join(VID_DIR, fn)
        vtt = os.path.join(VID_DIR, f"{vid}.hi.vtt")
        dur = get_duration(mp4)
        cues, pauses = parse_vtt_clean(vtt)
        cuts = detect_cuts(mp4, max_sec=min(240, int(dur)), thresh=0.25)
        shot_lens = [round(cuts[i] - cuts[i - 1], 2) for i in range(1, len(cuts))]
        avg_shot = round(sum(shot_lens) / max(1, len(shot_lens)), 2)

        print(f"📊 {vid}: dur={dur:.0f}s | cuts_in_240s={len(cuts)-1} | avg_shot={avg_shot}s | cues={len(cues)} | pauses(>0.45s)={len(pauses)}", flush=True)

        # Generate key visual contact sheets:
        # Sheet A: Hook & Opening 2.5 min (every 6s for long docs, every 2s for shorts)
        if dur <= 90:
            make_grid(mp4, os.path.join(SHEET_DIR, f"{vid}_open.jpg"), 0, min(dur, 40), "fps=0.5", cols=4, rows=5, w=270, h=480)
        else:
            make_grid(mp4, os.path.join(SHEET_DIR, f"{vid}_open.jpg"), 2, 120, "fps=1/6", cols=5, rows=4)
            # Sheet B: Mid-body sampling across whole video
            step = max(12, int((dur - 140) / 20))
            make_grid(mp4, os.path.join(SHEET_DIR, f"{vid}_mid.jpg"), 130, max(60, dur - 140), f"fps=1/{step}", cols=5, rows=4)

        # Extra granular 2.5-second study grids for User's hero video vMrV3wI_cpY + Jared Owen 0AqxJn_iLxs
        if vid == "vMrV3wI_cpY":
            make_grid(mp4, os.path.join(SHEET_DIR, f"{vid}_hook_2s.jpg"), 0, 50, "fps=0.4", cols=5, rows=4)
            make_grid(mp4, os.path.join(SHEET_DIR, f"{vid}_cutouts_mid.jpg"), 420, 120, "fps=1/6", cols=5, rows=4)
            make_grid(mp4, os.path.join(SHEET_DIR, f"{vid}_climax.jpg"), max(0, dur - 180), 160, "fps=1/8", cols=5, rows=4)
        if vid == "0AqxJn_iLxs":
            make_grid(mp4, os.path.join(SHEET_DIR, f"{vid}_cutaway.jpg"), 180, 120, "fps=1/6", cols=5, rows=4)

        report[vid] = {
            "duration_s": round(dur, 1),
            "cuts_first_240s": cuts,
            "avg_shot_s": avg_shot,
            "total_cues": len(cues),
            "pauses_sample": pauses[:15],
            "cues_opening": cues[:25],
        }
        # Save cleaned transcript cues per video
        if cues:
            with open(os.path.join(SHEET_DIR, f"{vid}_cues.json"), "w", encoding="utf-8") as f:
                json.dump({"cues": cues, "pauses": pauses}, f, ensure_ascii=False, indent=2)

    with open(os.path.join(SHEET_DIR, "analysis_summary.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("✅ SAVED ANALYSIS SUMMARY TO:", os.path.join(SHEET_DIR, "analysis_summary.json"))


if __name__ == "__main__":
    main()
