"""v5.0 Deep Forensic Craft Study: Audio Transients, Pixel Lighting/DOF/Palette Curves, Motion Energy & 0.5s Craft Sheets."""
import json
import os
import re
import subprocess
import numpy as np
from scipy.ndimage import laplace

VID_DIR = "/Users/mrakash/Desktop/CATELL/study_vault/videos"
SHEET_DIR = "/Users/mrakash/Desktop/CATELL/study_vault/sheets"
OUT_JSON = "/Users/mrakash/Desktop/CATELL/study_vault/clusters/forensic_metrics_v5.json"

TARGET_VIDEOS = [
    ("uHjkkrlJHXM", "ZackD_Short_WallSt", 32),
    ("0cKZiJCtCzA", "ZackD_Short_SpiderMan", 32),
    ("03PJMQ5b2PE", "Fern_JewelHeist", 300),
    ("dKvb6G56vPo", "PoH_SivakasiDisaster", 300),
    ("kCntm8Z2Oag", "PoH_KakoriHistorical", 300),
    ("2rNngXiqWzY", "PoH_26_11_Attack", 300),
    ("aV1SXJ9Km_0", "PoH_NuclearWinter", 300),
    ("vMrV3wI_cpY", "PoH_StreetDogs", 300),
    ("-e72F_bBcqA", "Dhruv_UttarkashiTunnel", 300),
    ("PRWwXeRIvoI", "Animagraffs_NuclearPlant", 300),
    ("0AqxJn_iLxs", "JaredOwen_Orion", 300),
]


def analyze_audio(mp4_path, max_sec=300):
    sr = 8000
    cmd = [
        "ffmpeg", "-v", "error", "-t", str(max_sec), "-i", mp4_path,
        "-ac", "1", "-ar", str(sr), "-f", "f32le", "pipe:1"
    ]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0 or len(r.stdout) < sr * 2:
        return {}
    wav = np.frombuffer(r.stdout, dtype=np.float32)
    win = int(sr * 0.05)  # 50ms windows -> 20 Hz envelope
    n_win = len(wav) // win
    if n_win < 10:
        return {}
    frames = wav[:n_win * win].reshape(n_win, win)
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    db = 20.0 * np.log10(rms)
    med_db = float(np.median(db))
    p10_db = float(np.percentile(db, 10))
    p95_db = float(np.percentile(db, 95))
    # Count SFX / sub-bass / impact transient spikes (> +7.5 dB above median separated by >= 0.4s)
    spikes = []
    for idx in np.where(db > med_db + 7.5)[0]:
        t = idx * 0.05
        if not spikes or t - spikes[-1] >= 0.4:
            spikes.append(round(t, 2))
    # Count dramatic silence gaps (< med_db - 18 dB lasting >= 0.25s)
    silent = db < max(-48.0, med_db - 18.0)
    gaps = []
    in_gap = False
    g0 = 0
    for i, s in enumerate(silent):
        if s and not in_gap:
            in_gap, g0 = True, i
        elif not s and in_gap:
            dur = (i - g0) * 0.05
            if dur >= 0.25:
                gaps.append((round(g0 * 0.05, 2), round(dur, 2)))
            in_gap = False
    dur_min = (n_win * 0.05) / 60.0
    return {
        "analyzed_s": round(n_win * 0.05, 1),
        "median_db": round(med_db, 1),
        "dynamic_range_p95_p10_db": round(p95_db - p10_db, 1),
        "impact_spikes_per_min": round(len(spikes) / max(0.1, dur_min), 1),
        "dramatic_pauses_per_min": round(len(gaps) / max(0.1, dur_min), 1),
        "sample_pauses": gaps[:8],
    }


def analyze_visual_craft(mp4_path, max_sec=240):
    w, h = 160, 90
    # Sample at 2 fps so we get real inter-frame motion over 0.5s steps + lighting/DOF stats
    cmd = [
        "ffmpeg", "-v", "error", "-t", str(max_sec), "-i", mp4_path,
        "-vf", f"fps=2,scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"
    ]
    r = subprocess.run(cmd, capture_output=True)
    fbytes = w * h * 3
    n = len(r.stdout) // fbytes
    if n < 6:
        return {}
    arr = np.frombuffer(r.stdout[:n * fbytes], dtype=np.uint8).reshape(n, h, w, 3).astype(np.float32) / 255.0

    luma = 0.2126 * arr[:, :, :, 0] + 0.7152 * arr[:, :, :, 1] + 0.0722 * arr[:, :, :, 2]
    p10 = float(np.median(np.percentile(luma, 10, axis=(1, 2))))
    p50 = float(np.median(np.percentile(luma, 50, axis=(1, 2))))
    p90 = float(np.median(np.percentile(luma, 90, axis=(1, 2))))

    # Color saturation discipline: median sat vs p95 highlight sat (60-30-10 rule!)
    cmax = arr.max(axis=3)
    cmin = arr.min(axis=3)
    sat = np.where(cmax > 1e-4, (cmax - cmin) / (cmax + 1e-4), 0.0)
    sat_med = float(np.median(sat))
    sat_p95 = float(np.percentile(sat, 95))

    # Split-tone measurement: cool blue bias in shadows (<p30 luma) vs warm bias in highlights (>p80 luma)
    shad_mask = luma < 0.20
    hi_mask = luma > 0.65
    shad_warmth = float(np.mean(arr[shad_mask, 0] - arr[shad_mask, 2])) if np.any(shad_mask) else 0.0
    hi_warmth = float(np.mean(arr[hi_mask, 0] - arr[hi_mask, 2])) if np.any(hi_mask) else 0.0

    # DOF Ratio: Laplacian sharpness in inner 50% vs outer border ring across sample frames
    cy0, cy1, cx0, cx1 = h // 4, (3 * h) // 4, w // 4, (3 * w) // 4
    border_mask = np.ones((h, w), dtype=bool)
    border_mask[cy0:cy1, cx0:cx1] = False
    dof_ratios = []
    for i in range(0, n, 4):
        lp = np.abs(laplace(luma[i]))
        center_sharp = float(np.var(lp[cy0:cy1, cx0:cx1]))
        edge_sharp = float(np.var(lp[border_mask]))
        if edge_sharp > 1e-7:
            dof_ratios.append(center_sharp / edge_sharp)
    dof_ratio = float(np.median(dof_ratios)) if dof_ratios else 1.0

    # Motion continuity: percentage of 0.5s steps that show noticeable visual/camera change (not dead static)
    diffs = np.mean(np.abs(luma[1:] - luma[:-1]), axis=(1, 2))
    # Exclude huge cut spikes (>0.12) to inspect intra-shot camera/subject motion
    intra = diffs[diffs < 0.12]
    active_motion_pct = float(100.0 * np.mean(intra > 0.008)) if len(intra) else 0.0
    median_motion = float(np.median(intra)) if len(intra) else 0.0

    # Shot cut distribution over full analyzed window
    cut_thresh = 0.18
    cut_idx = [0]
    for i, d in enumerate(diffs):
        if d > cut_thresh and (i - cut_idx[-1]) >= 2:
            cut_idx.append(i)
    shot_durs = [round((cut_idx[k] - cut_idx[k - 1]) * 0.5, 2) for k in range(1, len(cut_idx))]
    return {
        "frames_sampled_2fps": n,
        "luma_p10_shadow": round(p10, 3),
        "luma_p50_mid": round(p50, 3),
        "luma_p90_hi": round(p90, 3),
        "contrast_ratio_p90_p10": round(p90 / max(0.02, p10), 2),
        "saturation_median": round(sat_med, 3),
        "saturation_p95_accent": round(sat_p95, 3),
        "shadow_R_minus_B": round(shad_warmth, 3),
        "highlight_R_minus_B": round(hi_warmth, 3),
        "center_to_edge_sharpness_dof": round(dof_ratio, 2),
        "active_camera_motion_pct": round(active_motion_pct, 1),
        "median_intra_motion": round(median_motion, 4),
        "shot_count": len(shot_durs),
        "shot_p25_s": round(float(np.percentile(shot_durs, 25)), 2) if shot_durs else 0.0,
        "shot_median_s": round(float(np.median(shot_durs)), 2) if shot_durs else 0.0,
        "shot_p75_s": round(float(np.percentile(shot_durs, 75)), 2) if shot_durs else 0.0,
    }


def make_sheet(vid, out_name, ss, t, vf, tile, w, h):
    mp4 = os.path.join(VID_DIR, f"{vid}.mp4")
    out_p = os.path.join(SHEET_DIR, out_name)
    cmd = [
        "ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(t), "-i", mp4,
        "-vf", f"{vf},scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,tile={tile}",
        "-frames:v", "1", out_p
    ]
    subprocess.run(cmd, check=False)


def main():
    results = {}
    for vid, label, dur_cap in TARGET_VIDEOS:
        mp4 = os.path.join(VID_DIR, f"{vid}.mp4")
        if not os.path.exists(mp4):
            continue
        aud = analyze_audio(mp4, max_sec=dur_cap)
        vis = analyze_visual_craft(mp4, max_sec=dur_cap)
        results[label] = {"id": vid, "audio": aud, "visual": vis}
        print(
            f"[{label:24s}] med_shot={vis.get('shot_median_s')}s (p25={vis.get('shot_p25_s')}, p75={vis.get('shot_p75_s')}) "
            f"| luma={vis.get('luma_p10_shadow')}/{vis.get('luma_p50_mid')}/{vis.get('luma_p90_hi')} (C={vis.get('contrast_ratio_p90_p10')}x) "
            f"| sat={vis.get('saturation_median')}->{vis.get('saturation_p95_accent')} | DOF={vis.get('center_to_edge_sharpness_dof')}x "
            f"| motion={vis.get('active_camera_motion_pct')}% | spikes/m={aud.get('impact_spikes_per_min')} | pauses/m={aud.get('dramatic_pauses_per_min')}",
            flush=True
        )

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    # Generate high-resolution 0.5s / 1.0s Craft Breakdown Sheets!
    make_sheet("uHjkkrlJHXM", "craft_zack_uHj_full_05s.jpg", 0, 32, "fps=2", "8x8", 216, 384)
    make_sheet("0cKZiJCtCzA", "craft_zack_0cK_full_05s.jpg", 0, 32, "fps=2", "8x8", 216, 384)
    make_sheet("03PJMQ5b2PE", "craft_fern_03PJ_open_05s.jpg", 0, 24, "fps=2", "6x8", 320, 180)
    make_sheet("dKvb6G56vPo", "craft_poh_sivakasi_1s.jpg", 12, 48, "fps=1", "6x8", 320, 180)
    make_sheet("-e72F_bBcqA", "craft_dhruv_tunnel_1s.jpg", 0, 48, "fps=1", "6x8", 320, 180)
    make_sheet("PRWwXeRIvoI", "craft_animagraffs_2s.jpg", 20, 96, "fps=0.5", "6x8", 320, 180)
    print("✅ SAVED v5.0 FORENSIC METRICS & 6 HIGH-RES CRAFT SHEETS!")


if __name__ == "__main__":
    main()
