"""Compose rendered seg/s*.mp4 + Chrome transparent PNG overlays + voice/mix.wav -> final MP4 + QA contact sheet."""
import argparse
import glob
import json
import os
import subprocess as S


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_mp4", help="Destination MP4 file path")
    ap.add_argument("--timeline", default="voice/story_timeline.json")
    ap.add_argument("--audio", default="voice/mix.wav")
    ap.add_argument("--aspect", default="16:9")
    args = ap.parse_args()

    tw, th = (1080, 1920) if args.aspect == "9:16" else (1280, 720)
    tl = json.load(open(args.timeline))
    segs = sorted(glob.glob("seg/s[0-9][0-9].mp4"))
    assert len(segs) == len(tl), f"Expected {len(tl)} segments, found {len(segs)}: {segs}"

    open("seg/list.txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in segs))
    S.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg/list.txt", "-c", "copy", "out/pic_raw.mp4"], check=True)

    inputs = ["-i", "out/pic_raw.mp4", "-i", "out/ov/badge.png"]
    for sc in tl:
        inputs += ["-i", f"out/ov/ov_{sc['id']}.png"]

    fc = [f"[0:v]scale={tw}:{th}:flags=lanczos[base]", "[base][1:v]overlay=0:0[v0]"]
    prev = "v0"
    for idx, sc in enumerate(tl):
        inp_idx = idx + 2
        t0 = round(sc.get("vo_start", sc["start"] + 0.45) - 0.10, 3)
        t1 = round(sc.get("vo_start", sc["start"] + 0.45) + sc["vo_dur"] + 0.25, 3)
        nxt = f"v{idx + 1}"
        fc.append(f"[{prev}][{inp_idx}:v]overlay=0:0:enable='between(t,{max(0, t0)},{t1})'[{nxt}]")
        prev = nxt

    out_mp4 = os.path.abspath(args.out_mp4)
    os.makedirs(os.path.dirname(out_mp4) or ".", exist_ok=True)
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        *inputs,
        "-i", args.audio,
        "-filter_complex", ";".join(fc),
        "-map", f"[{prev}]",
        "-map", f"{len(tl) + 2}:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-maxrate", "16M", "-bufsize", "24M", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart",
        out_mp4,
    ]
    S.run(cmd, check=True)

    step = max(1.0, float(tl[-1]["end"]) / 8.0)
    S.run([
        "ffmpeg", "-v", "error", "-y", "-i", out_mp4,
        "-vf", f"fps=1/{step:.2f},scale=480:-1,tile=4x2", "-frames:v", "1",
        "out/final_sheet.jpg",
    ], check=True)
    print("FINAL READY:", out_mp4, round(os.path.getsize(out_mp4) / 1048576, 2), "MB")


if __name__ == "__main__":
    main()
