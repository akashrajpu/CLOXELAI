"""Synthesize v5.0 Master Craft Bible merging v4.0 cues/clusters + v5.0 forensic pixel/audio/DOF metrics + verified Blender engineering recipes."""
import json
import os
import shutil

V4_PATH = "/Users/mrakash/Desktop/CATELL/study_vault/clusters/blender_director_clusters.json"
MET_PATH = "/Users/mrakash/Desktop/CATELL/study_vault/clusters/forensic_metrics_v5.json"
V5_PATH = "/Users/mrakash/Desktop/CATELL/study_vault/clusters/blender_master_craft_v5.json"
SKILL_RES = "/Users/mrakash/Desktop/CATELL/.agents/skills/cartoon-blender-new/resources/director_clusters.json"


def main():
    v4 = json.load(open(V4_PATH, encoding="utf-8"))
    metrics = json.load(open(MET_PATH, encoding="utf-8"))

    v5 = {
        "schema_version": "5.0-master-craft",
        "studied_corpus": v4["studied_corpus"],
        "forensic_measurements_v5": metrics,
        "clusters": v4["clusters"],
        "v5_craft_engineering_rules": {
            "1_9x16_vertical_reels_grammar": {
                "measured_benchmarks": "Zack D Films (med_shot 1.5s-2.25s, motion=100.0%) + Fern (med_shot 1.5s, contrast=10.23x, spikes/min=25.8)",
                "target_micro_shot_count_for_40s": "18 to 24 crisp beats (1.5s - 2.3s avg, NEVER >3.5s on a single angle)",
                "frame_fill_rule": "Hero subject/prop/face fills 55%-80% of vertical frame height; cut between Extreme Macro (85mm), Low Worm-Eye Hero (24mm), 90-deg Top-Down Bird's-Eye, OTS Foreground Blur, and Clean Cutaway",
                "angle_jump_rule": "Every cut must shift camera azimuth >= 45 deg OR switch shot scale (Wide -> Macro -> Top-Down) so two consecutive frames never look like the same posture",
                "caption_rule": "Pure white bold Hindi/English phrase (2-4 words per beat) with dark stroke/drop-shadow at y=73% vertical height; ZERO heavy black bars stretching across the bottom",
                "motion_continuity": "100% of frames must have smooth ease-in-out dolly/orbit/push or subtle handheld drift (zero dead static holds except deliberate 0.8s pitch-black pause drops)"
            },
            "2_three_plane_staging_and_dof": {
                "measured_benchmarks": "Dhruv Tunnel DOF=2.04x | Jared Owen DOF=2.06x | Animagraffs DOF=1.69x | Fern DOF=1.58x | PoH Kakori DOF=1.58x",
                "rule": "Never leave midground empty on a flat plane. Build 3 layers: (1) Defocused foreground occluder (rusted pipe, chainlink fence, medical glass, window frame), (2) Razor-sharp rim-lit hero in mid-plane, (3) Volumetric hazy/lit city or industrial silhouette behind",
                "camera_fstop": "Use f/2.0 - f/2.8 for macro gauges/valves/dossiers/faces, f/3.5 - f/4.5 for medium dioramas, and f/8.0+ only for full overhead maps"
            },
            "3_color_60_30_10_and_contrast_curve": {
                "measured_benchmarks": "Fern luma=0.065/0.213/0.668 (C=10.23x), sat=0.187->0.762 | PoH Kakori sat=0.23->0.961 | Dhruv sat=0.159->0.779",
                "rule": "Keep 60%-70% of architectural/street environment desaturated (saturation <= 0.25, shadow luma 0.06-0.10), 25%-30% cool/slate shadow fill (blue/cyan shadow bias), and reserve >0.75 saturation ONLY for the 10% narrative target (crimson alarm/MIC tank, toxic chartreuse haze, emerald clay victim, or glowing orange focus prop)"
            },
            "4_blender_geometry_detail_standards": {
                "industrial_facility_ucil": "NO plain cylinders/boxes. Tanks need hemispherical/torispherical end-caps, saddle cradles, bolted manway flanges, circumferential weld/stiffener rings, overhead pipe manifolds with 90-deg elbows & red valve handwheels, caged vertical ladders, concrete dikes/curbs, steel truss walkways, and a 1.8m human scale figure for instant scale perception (Animagraffs rule)",
                "indian_street_architecture": "NO flat rectangles with yellow box windows. Build stepped parapets, pitched corrugated tin/tile roofs with overhanging rafters, recessed window frames with wooden shutters, front verandas/pillars, roadside curbs & wet reflective puddles, utility poles with sagging catenary wires, handcarts/bicycles/crates",
                "xray_medical_cutaway": "Multi-part anatomical bust (outer Fresnel cyan ghost glass at 0.22 opacity + internal translucent ribcage bars & spine + glowing pulsing crimson trachea rings + bifurcated dual bronchi & lung lobes + swirling toxic green vapor particles entering airway)",
                "memorial_and_interiors": "Never float frames in empty black void. Mount carved wooden portrait frames with marigold ('genda') garlands onto textured interior plaster walls, lit by warm practical tungsten wall sconce + mourning foreground silhouettes (PoH Sivakasi rule)",
                "maps_and_dossiers": "1920x1920 crisp high-DPI canvas textures: (a) 3D extruded gold/slate terrain relief + glowing animated dashed plume/wind vector + concentric shockwave/radius rings (`1 KM`, `3 KM`, `5 KM`, `500,000+`); (b) Angled multi-layer investigation folder/newspaper at 3-deg tilt + circular seal + REAL animated yellow highlighter stroke sweeping text + red investigation pinboard strings"
            },
            "5_compositor_and_audio_sync": {
                "compositor_chain": "AgX Medium High Contrast -> Glare (FOG_GLOW, threshold 1.15, size 7) -> Subtle Lens Dispersion (0.004-0.006) -> Soft Radial Vignette -> Optional 16mm grain",
                "audio_density": "Target 15-26 subtle SFX/impact transients per minute (every ~2.3-3.5s: sub-bass thump on cuts, pressurized valve hiss on E-610 macro, siren pulse on alarm, paper rustle + marker swoosh on dossier, radar ping on map shockwaves) + 0.3s-0.6s micro-pauses before reveal lines"
            }
        }
    }

    with open(V5_PATH, "w", encoding="utf-8") as f:
        json.dump(v5, f, ensure_ascii=False, indent=2)
    shutil.copyfile(V5_PATH, SKILL_RES)
    print(f"✅ Wrote v5.0 Master Craft Bible to:\n  {V5_PATH}\n  {SKILL_RES}")


if __name__ == "__main__":
    main()
