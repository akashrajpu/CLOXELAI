"""Deep quantitative script-to-visual transition miner + 1fps sequence sheet generator."""
import json
import os
import re
import subprocess
from collections import Counter

VID_DIR = "/Users/mrakash/Desktop/CATELL/study_vault/videos"
SHEET_DIR = "/Users/mrakash/Desktop/CATELL/study_vault/sheets"


def make_1fps_seq(vid, start_s, dur_s, out_name):
    mp4 = os.path.join(VID_DIR, f"{vid}.mp4")
    out_p = os.path.join(SHEET_DIR, out_name)
    cmd = [
        "ffmpeg", "-v", "error", "-y", "-ss", str(start_s), "-t", str(dur_s), "-i", mp4,
        "-vf", "fps=1,scale=384:216:force_original_aspect_ratio=decrease,pad=384:216:(ow-iw)/2:(oh-ih)/2,tile=5x5",
        "-frames:v", "1", out_p
    ]
    subprocess.run(cmd, check=False)


def analyze_all_cues():
    cue_files = sorted(f for f in os.listdir(SHEET_DIR) if f.endswith("_cues.json"))
    all_cues = []
    for cf in cue_files:
        vid = cf.replace("_cues.json", "")
        d = json.load(open(os.path.join(SHEET_DIR, cf), encoding="utf-8"))
        for c in d.get("cues", []):
            all_cues.append((vid, c["start"], c["end"], c["text"]))

    patterns = {
        "cold_open_or_time_hook": r"(उस रात|us raat|देर रात|der raat|बज रहे|baje|सुबह|subah|दिसंबर|नवंबर|अगस्त)",
        "chapter_pivot_reset": r"(शुरू से शुरू|shuru se|शुरू होती है|समझने के लिए|जाना पड़ेगा)",
        "question_hook_pivot": r"(लेकिन सवाल|सवाल यह है|क्यों|कैसे|आखिर|क्या होगा|सोचो|imagine|\?)",
        "proof_document_cite": r"(रिपोर्ट|report|सुप्रीम कोर्ट|supreme court|WHO|अखबार|ट्वीट|tweet|डेटा|data|अनुसार|मुताबिक)",
        "stat_shock_number": r"(\d+\s*(लाख|करोड़|हजार|फीसद|प्रतिशत|percent|%|साल|दिन|घंटे|फीट|किलोमीटर|km))",
        "anatomy_symptom_xray": r"(गले|सांस|फेफड़|दिल|दिमाग|खून|झटके|जहर|गैस|दर्द|मौत)",
        "location_map_move": r"(नक्श|बॉर्डर|पाकिस्तान|चीन|भारत|इराक|मुंबई|दिल्ली|राजस्थान|समुद्र|किलोमीटर)",
        "underground_internal": r"(जमीन के नीचे|गड्ढे|बंकर|अंदर|कमरे|सीक्रेट|छुपा)",
        "solution_step_action": r"(सॉल्यूशन|समाधान|स्टेप|step|तरीका|पहला|दूसरा|तीसरा|रोकने|मॉडल|बदलाव)",
        "contrast_twist": r"(लेकिन|पर असलियत|असल में|मगर|हैरानी की बात|खिलौना|नकली|धोखा)",
    }

    counts = {k: 0 for k in patterns}
    examples = {k: [] for k in patterns}
    for vid, t0, t1, txt in all_cues:
        for pk, pat in patterns.items():
            if re.search(pat, txt, re.IGNORECASE):
                counts[pk] += 1
                if len(examples[pk]) < 5:
                    examples[pk].append(f"[{vid} @{t0}s] {txt}")

    print(f"MINED {len(all_cues)} TOTAL NARRATION CUES ACROSS {len(cue_files)} VIDEOS:")
    for k, v in counts.items():
        print(f"  {k:26s}: {v:4d} hits ({100.0 * v / max(1, len(all_cues)):4.1f}%)")
        for ex in examples[k][:2]:
            print(f"      -> {ex[:105]}")

    with open(os.path.join(SHEET_DIR, "narrative_trigger_stats.json"), "w", encoding="utf-8") as f:
        json.dump({"total_cues": len(all_cues), "counts": counts, "examples": examples}, f, ensure_ascii=False, indent=2)


def main():
    # Generate continuous 1-FPS 25-second transition sequences to inspect EVERY cut & transition frame-by-frame!
    make_1fps_seq("vMrV3wI_cpY", 0, 25, "seq1fps_vMrV_0_25.jpg")
    make_1fps_seq("vMrV3wI_cpY", 145, 25, "seq1fps_vMrV_145_170.jpg")  # Around 155s "shuru se shuru karte hain" pause!
    make_1fps_seq("2rNngXiqWzY", 10, 25, "seq1fps_2rNng_10_35.jpg")
    make_1fps_seq("aV1SXJ9Km_0", 0, 25, "seq1fps_aV1S_0_25.jpg")
    analyze_all_cues()
    print("✅ 1FPS SEQUENCES & 4700-CUE STATS GENERATED!")


if __name__ == "__main__":
    main()
