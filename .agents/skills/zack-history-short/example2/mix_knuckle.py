"""Audio for "The Man Who Cracked One Hand": voice + knuckle pops on every on-screen crack + real recorded ambience + kit accents.
python mix_knuckle.py -> voice/mix.wav (-14 LUFS)"""
import subprocess, os, json
H = os.path.dirname(os.path.abspath(__file__)); KIT = H + "/sfx/kit/"; S = H + "/sfx/"
W = json.load(open(H + "/voice/words.json"))
def wt(word, after=0.0):
    for x in W:
        if x["s"] >= after and x["w"].strip(".,?!\"'").lower() == word.lower(): return x["s"]
DUR = 59.95 + 1.3
t_left = wt("left"); t_every = wt("Every"); t_right = wt("right"); t_sixty = wt("cracking", 54)
CRACKS = [0.55, 1.3, 2.05, 2.9,
          t_every + 0.3, t_left + 0.15, wt("twice") + 0.1, wt("day", t_left + 1) + 0.1, t_right - 0.4,
          24.4, 25.3, 26.4, 28.3, 29.4,
          30.4, 31.0, 31.9, 32.5, 33.0, 33.6, 34.3, 34.9, 35.6, 36.3, 37.0, 37.6, 38.25,
          t_sixty + 0.05, t_sixty + 0.6]
EV = [  # (start s, file, gain dB, source offset s, length s, extra filter)
    (0.0, S + "clock.ogg", -2, 0.0, 9.6, "afade=t=out:st=9.0:d=0.6"),                    # kitchen clock
    (9.62, S + "clock.ogg", -6, 2.0, 14.0, "afade=t=in:d=0.3,afade=t=out:st=13.4:d=0.6"),
    (23.62, S + "fire.ogg", 10, 2.0, 6.3, "lowpass=f=4000,afade=t=in:d=0.3,afade=t=out:st=5.8:d=0.5"),  # evening stove
    (wt("10") - 0.3, KIT + "whoosh-slow-medium.ogg", -12, 0, 2.0, ""),
    (wt("30") - 0.3, KIT + "whoosh-slow-medium.ogg", -12, 0, 2.0, ""),
    (wt("50") - 1.8, KIT + "riser-2s-soft.ogg", -10, 0, 2.0, ""),
    (wt("50"), KIT + "boom-hit-medium.ogg", -9, 0, 2.5, ""),                              # 35 -> 83
    (wt("difference") - 0.05, KIT + "boom-drop-soft.ogg", -9, 0, 2.0, ""),
    (46.62, KIT + "props-page-turn.ogg", -5, 0, 1.2, ""),                                # the journal
    (wt("walked") - 0.2, S + "applause.wav", -8, 0, 5.2, "afade=t=out:st=4.0:d=1.2"),
    (wt("walked") - 0.4, S + "crowd.ogg", 2, 8.0, 3.5, "lowpass=f=2500,afade=t=in:d=0.5,afade=t=out:st=2.6:d=0.9"),
    (wt("Mom", 57) - 2.0, KIT + "riser-2s-soft.ogg", -14, 0, 2.0, ""),
    (wt("wrong", 58) + 0.1, KIT + "bass-rumble-long.ogg", -16, 0, 2.6, "afade=t=out:st=1.8:d=0.8"),
]
for c in CRACKS: EV.append((c - 0.02, S + "knuckle_crack.wav", -6, 0, 0.2, ""))
for c in (9.62, 23.62, 29.9, 39.12, 46.62, 49.36, 54.2):                              # soft air on the cuts
    EV.append((c - 0.15, KIT + "whoosh-fast-soft.ogg", -18, 0, 0.8, ""))
args = ["ffmpeg", "-v", "error", "-y", "-i", H + "/voice/vo.wav"]
fil = []
for i, (t, f, g, off, ln, ex) in enumerate(EV):
    args += ["-ss", str(off), "-t", str(ln), "-i", f]
    chain = f"[{i+1}:a]aformat=sample_rates=48000:channel_layouts=stereo"
    if ex: chain += "," + ex
    chain += f",volume={g}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]"
    fil.append(chain)
fil.append("".join(f"[s{i}]" for i in range(len(EV))) + f"amix=inputs={len(EV)}:normalize=0[sfx]")
fil.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v][vk]")
fil.append("[sfx][vk]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=300[duck]")
fil.append(f"[v][duck]amix=inputs=2:normalize=0,apad,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=9[out]")
args += ["-filter_complex", ";".join(fil), "-map", "[out]", "-ar", "48000", H + "/voice/mix.wav"]
subprocess.run(args, check=True); print("mix ->", H + "/voice/mix.wav")
