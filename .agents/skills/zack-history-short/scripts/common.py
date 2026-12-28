"""Shared helpers for the video-editor skill scripts."""
import subprocess, json, os, sys, shutil

FONT_BOLD = "C:/Windows/Fonts/ariblk.ttf"      # Arial Black - caption/title font
FONT_FALLBACK = "C:/Windows/Fonts/arialbd.ttf"

def font_path():
    return FONT_BOLD if os.path.exists(FONT_BOLD) else FONT_FALLBACK

def run(cmd, **kw):
    """Run a command, raise with stderr on failure."""
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"command failed: {' '.join(map(str, cmd[:6]))} ...")
    return r.stdout

def probe(path):
    out = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path])
    j = json.loads(out)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    fr = v["r_frame_rate"].split("/") if v else ["30", "1"]
    return {"duration": float(j["format"]["duration"]),
            "width": int(v["width"]) if v else 0, "height": int(v["height"]) if v else 0,
            "fps": float(fr[0]) / float(fr[1]) if float(fr[1]) else 30.0,
            "has_audio": a is not None}

def load_audio(path, sr=16000):
    """Decode any media file to mono float32 numpy array via ffmpeg."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(sr), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

def fmt_ts(t, sep=","):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", sep)

def save_json(obj, path):
    with open(path, "w", encoding="utf-8") as f: json.dump(obj, f, indent=1, ensure_ascii=False)

def load_json(path):
    with open(path, encoding="utf-8") as f: return json.load(f)
