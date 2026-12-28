"""Audio for "The Olympic Nap": voice + room/field ambience + foley synced to the action + kit accents -> voice/mix.wav (-14 LUFS)"""
import subprocess, os, json
H = os.path.dirname(os.path.abspath(__file__)); KIT = H + "/sfx/kit/"; S = H + "/sfx/"
W = json.load(open(H + "/voice/words.json")); SH = json.load(open(H + "/voice/shots.json"))
def wt(word, after=0.0):
    for x in W:
        if x["s"] >= after and x["w"].strip(".,?!\"'").lower() == word.lower(): return x["s"]
T = {n: (a - 1) / 30 for n, (a, b) in SH.items()}; TE = {n: b / 30 for n, (a, b) in SH.items()}
DUR = TE["finish"]
EV = [  # (start s, file, gain dB, src offset, length, extra filter)
    (0.0, S + "crowd.ogg", -6, 3.0, T["road"], f"lowpass=f=1800,afade=t=out:st={T['road']-0.4}:d=0.4"),         # gambling-hall murmur
    (wt("lost") + 0.1, S + "coins.wav", -4, 0, 1.6, ""),                                                          # dealer rakes the pot
    (wt("all"), KIT + "boom-drop-soft.ogg", -10, 0, 2.0, ""),
    (T["road"], S + "cicadas.wav", -12, 0, T["shorts"] - T["road"], "afade=t=in:d=0.3"),                          # hot field
    (T["road"] + 0.2, S + "steps_walk.wav", -10, 0, T["shorts"] - T["road"] - 0.2, ""),
    (T["shorts"], S + "crowd.ogg", -2, 10.0, T["run"] - T["shorts"], "afade=t=in:d=0.2,afade=t=out:st=2.4:d=0.4"),   # stadium crowd at the start
    (T["run"], S + "cicadas.wav", -13, 5, T["nap"] - T["run"], "afade=t=in:d=0.3"),
    (T["run"], S + "steps_run.wav", -9, 0, T["orchard"] - T["run"], ""),
    (wt("ate") - 0.05, S + "crunch.wav", -3, 0, 0.45, ""), (wt("ate") + 0.75, S + "crunch.wav", -5, 0, 0.45, ""),   # two bites
    (wt("rotten") - 0.1, KIT + "boom-hit-medium.ogg", -14, 0, 1.5, ""),
    (wt("stomach"), S + "growl.wav", -2, 0, 1.6, ""),
    (T["nap"], S + "cicadas.wav", -14, 11, T["wake"] - T["nap"], "afade=t=in:d=0.4"),
    (wt("asleep") - 0.3, S + "snore.wav", -8, 0, 3.0, "afade=t=out:st=2.4:d=0.6"),
    (wt("Olympics") - 0.9, S + "steps_run.wav", -14, 0, 2.2, "afade=t=in:d=0.6,afade=t=out:st=1.6:d=0.6"),       # rival runs past
    (wt("woke") - 0.15, KIT + "whoosh-fast-soft.ogg", -10, 0, 0.8, ""),
    (T["again"], S + "steps_run.wav", -8, 0, T["finish"] - T["again"], ""),
    (T["finish"] - 0.3, S + "crowd.ogg", 1, 14.0, DUR - T["finish"] + 0.3, "afade=t=in:d=0.5"),                   # stadium
    (T["finish"] + 0.2, S + "applause.wav", -9, 0, DUR - T["finish"], "afade=t=out:st=2.6:d=0.6"),
    (wt("fourth") - 1.6, KIT + "riser-2s-soft.ogg", -12, 0, 1.6, ""),
    (wt("fourth"), KIT + "boom-hit-medium.ogg", -8, 0, 2.2, ""),
]
for c in (T["road"], T["shorts"], T["run"], T["orchard"], T["nap"], T["again"], T["finish"]):
    EV.append((c - 0.15, KIT + "whoosh-fast-soft.ogg", -18, 0, 0.8, ""))
args = ["ffmpeg", "-v", "error", "-y", "-i", H + "/voice/vo.wav"]; fil = []
for i, (t, f, g, off, ln, ex) in enumerate(EV):
    args += ["-ss", str(off), "-t", str(max(0.1, ln)), "-i", f]
    chain = f"[{i+1}:a]aformat=sample_rates=48000:channel_layouts=stereo" + ("," + ex if ex else "") + f",volume={g}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]"
    fil.append(chain)
fil.append("".join(f"[s{i}]" for i in range(len(EV))) + f"amix=inputs={len(EV)}:normalize=0[sfx]")
fil.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v][vk]")
fil.append("[sfx][vk]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=300[duck]")
fil.append(f"[v][duck]amix=inputs=2:normalize=0,apad,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=9[out]")
args += ["-filter_complex", ";".join(fil), "-map", "[out]", "-ar", "48000", H + "/voice/mix.wav"]
subprocess.run(args, check=True); print("mix ->", H + "/voice/mix.wav", round(DUR, 2), "s")
