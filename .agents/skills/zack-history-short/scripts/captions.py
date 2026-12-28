"""Burn viral-style word-by-word captions onto a video.

  python captions.py VIDEO TRANSCRIPT_JSON OUT.mp4 [--words 3] [--pos 0.72]
         [--color FFD400] [--upper] [--style viral|clean] [--size 1.0] [--ass-only]

viral: big bold Arial Black, thick outline, active word coloured + slightly bigger, chunk pops in.
clean: smaller lower-third subtitles, sentence chunks, no pop.
--pos = vertical position of caption baseline as fraction of height (0.72 for vertical Shorts,
        0.88 for landscape). --size scales the font.
"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(__file__))
from common import probe, load_json, run

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("transcript"); ap.add_argument("out")
ap.add_argument("--words", type=int, default=3); ap.add_argument("--pos", type=float, default=None)
ap.add_argument("--color", default="FFD400"); ap.add_argument("--upper", action="store_true")
ap.add_argument("--style", default="viral"); ap.add_argument("--size", type=float, default=1.0)
ap.add_argument("--ass-only", action="store_true")
a = ap.parse_args()
info = probe(a.video); W, H = info["width"], info["height"]
vertical = H > W
pos = a.pos if a.pos is not None else (0.72 if vertical else 0.86)
viral = a.style == "viral"
fs = int(min(W, H) * (0.078 if viral else 0.05) * a.size)
def ass_col(hexrgb): r, g, b = hexrgb[0:2], hexrgb[2:4], hexrgb[4:6]; return f"&H00{b}{g}{r}".upper()
HI = ass_col(a.color)
def ts(t):
    h, r = divmod(max(0, t), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"

words = [w for s in load_json(a.transcript)["segments"] for w in s.get("words", []) if w["w"]]
chunks, cur = [], []
maxw = a.words if viral else 8
for i, w in enumerate(words):
    if cur and (len(cur) >= maxw or w["s"] - cur[-1]["e"] > 0.45 or cur[-1]["w"][-1:] in ".?!"):
        chunks.append(cur); cur = []
    cur.append(w)
if cur: chunks.append(cur)

lines = []
for ci, ch in enumerate(chunks):
    nxt = chunks[ci + 1][0]["s"] if ci + 1 < len(chunks) else ch[-1]["e"] + 1.0
    end_chunk = min(ch[-1]["e"] + 0.25, nxt)
    toks = [(w["w"].upper() if (a.upper or viral) else w["w"]) for w in ch]
    if viral:
        for j, w in enumerate(ch):
            st = ch[0]["s"] if j == 0 else w["s"]
            en = ch[j + 1]["s"] if j + 1 < len(ch) else end_chunk
            if en <= st: continue
            parts = []
            for k, tk in enumerate(toks):
                parts.append("{\\c" + HI + "&\\fscx112\\fscy112}" + tk + "{\\r}" if k == j else tk)
            pop = "{\\fscx80\\fscy80\\t(0,90,\\fscx100\\fscy100)}" if j == 0 else ""
            lines.append(f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{pop}{' '.join(parts)}")
    else:
        lines.append(f"Dialogue: 0,{ts(ch[0]['s'])},{ts(end_chunk)},Cap,,0,0,0,,{' '.join(toks)}")

ol = max(2, int(fs * (0.09 if viral else 0.06)))
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{"Arial Black" if viral else "Arial"},{fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,{0 if viral else -1},0,0,0,100,100,1,0,1,{ol},{3 if viral else 2},2,{int(W*0.06)},{int(W*0.06)},{int(H*(1-pos))},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(lines) + "\n"
outdir = os.path.dirname(os.path.abspath(a.out)); assp = os.path.join(outdir, os.path.splitext(os.path.basename(a.out))[0] + ".ass")
with open(assp, "w", encoding="utf-8") as f: f.write(ass)
print(f"{len(chunks)} caption chunks -> {assp}")
if not a.ass_only:
    run(["ffmpeg", "-v", "error", "-y", "-i", os.path.abspath(a.video), "-vf",
         f"subtitles={os.path.basename(assp)}:fontsdir='C\\:/Windows/Fonts'", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
         "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", os.path.abspath(a.out)], cwd=outdir)
    print("captioned ->", a.out)
