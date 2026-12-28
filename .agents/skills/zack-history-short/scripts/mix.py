"""Build the full audio track: voice + real recorded SFX (sfx/) + a few kit accents.
python mix.py  ->  voice/mix.wav (32.3 s, -14 LUFS)"""
import subprocess, os
H = os.path.dirname(os.path.abspath(__file__))
KIT = H + "/sfx/kit/"
S = H + "/sfx/"
DUR = 32.4
# (start s, file, gain dB, source offset s, length s, extra filter)
EV = [
    (0.00, S + "clock.ogg", 4, 0.0, 3.6, "afade=t=out:st=3.0:d=0.6"),             # bedroom tick at night
    (3.50, S + "rooster.ogg", -9, 1.5, 4.0, "lowpass=f=3500,afade=t=out:st=3.2:d=0.8"),  # morning outside
    (6.14, S + "bell.oga", -7, 0.0, 4.3, "afade=t=in:d=0.2,afade=t=out:st=3.2:d=1.1"),   # church bell over the square
    (6.14, S + "crowd.ogg", 15, 8.0, 4.2, "lowpass=f=2500,afade=t=in:d=0.4,afade=t=out:st=3.6:d=0.6"),
    (10.66, KIT + "boom-hit-medium.ogg", -5, 0, 2.5, ""),             # "deleted"
    (11.96, S + "clock.ogg", 7, 0.0, 2.4, "atempo=2.0,afade=t=out:st=2.0:d=0.4"),    # clock racing
    (14.32, KIT + "whoosh-slow-medium.ogg", -10, 0, 2.0, ""),               # years rush by
    (14.32, KIT + "riser-2s-soft.ogg", -12, 0, 2.0, ""),
    (16.12, S + "crowd.ogg", 13, 24.0, 3.5, "lowpass=f=2500,afade=t=in:d=0.3,afade=t=out:st=3.0:d=0.5"),
    (16.12, S + "bell.oga", -16, 12.0, 3.5, "afade=t=out:st=2.5:d=1.0"),
    (21.10, KIT + "props-page-turn.ogg", -4, 0, 1.2, ""),            # "skipped"
    (22.20, KIT + "boom-drop-soft.ogg", -8, 0, 2.0, ""),             # "overnight"
    (23.70, S + "fire.ogg", 20, 2.0, 2.96, "lowpass=f=5000,afade=t=in:d=0.2,afade=t=out:st=2.6:d=0.36"),  # kitchen hearth
    (28.40, KIT + "foley-paper-touch.ogg", -6, 0, 0.8, ""),                   # calendar
    (29.40, KIT + "bass-rumble-long.ogg", -16, 0, 3.0, "afade=t=out:st=2.2:d=0.8"),
    (30.66, KIT + "faller-2s-soft.ogg", -15, 0, 1.7, ""),
]
for c in (3.42, 6.14, 10.36, 16.12, 23.70, 26.66):                                  # soft air on the big cuts
    EV.append((c - 0.15, KIT + "whoosh-fast-soft.ogg", -17, 0, 0.8, ""))

args = ["ffmpeg", "-v", "error", "-y", "-i", H + "/voice/vo.wav"]
fil = []
for i, (t, f, g, off, ln, ex) in enumerate(EV):
    args += ["-ss", str(off), "-t", str(ln * (2 if "atempo" in ex else 1)), "-i", f]
    chain = f"[{i+1}:a]aformat=sample_rates=48000:channel_layouts=stereo"
    if ex: chain += "," + ex
    chain += f",volume={g}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]"
    fil.append(chain)
sx = "".join(f"[s{i}]" for i in range(len(EV)))
fil.append(f"{sx}amix=inputs={len(EV)}:normalize=0[sfx]")
fil.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0,asplit=2[v][vk]")
fil.append("[sfx][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[duck]")
fil.append(f"[v][duck]amix=inputs=2:normalize=0,apad,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=9[out]")
args += ["-filter_complex", ";".join(fil), "-map", "[out]", "-ar", "48000", H + "/voice/mix.wav"]
subprocess.run(args, check=True)
print("mix ->", H + "/voice/mix.wav")
