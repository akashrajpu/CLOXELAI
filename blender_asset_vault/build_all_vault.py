"""
Master Night Builder for CATELL 3D Asset Vault:
Sequentially builds all 10 realistic PBR Blender packs, renders preview QA sheets,
and compiles the searchable keyword catalog (`asset_catalog.json`).
Run inside Blender:
  /Applications/Blender.app/Contents/MacOS/Blender -b -P /Users/mrakash/Desktop/CATELL/blender_asset_vault/build_all_vault.py
"""
import importlib
import json
import os
import sys
import time

VAULT_DIR = os.path.dirname(os.path.abspath(__file__))
if VAULT_DIR not in sys.path:
    sys.path.insert(0, VAULT_DIR)

from vault_lib import CAT_DIR, VAULT_ROOT

PACK_MODULES = [
    "pack_01_nature",
    "pack_02_architecture",
    "pack_03_infra",
    "pack_04_humans",
    "pack_05_animals",
    "pack_06_vehicles",
    "pack_07_interiors_props",
    "pack_08_landmarks",
    "pack_09_industrial_vfx",
    "pack_10_world_maps",
    "pack_11_household_food_tech",
    "pack_12_space_science",
    "pack_13_birds_marine",
    "pack_14_walkthrough_interiors",
    "pack_15_historical_warriors_weapons",
    "pack_16_photoreal_rigged_creatures",
    "pack_17_natural_worlds_palaces",
    "pack_18_grand_palaces_fortresses",
    "pack_19_mountains_floral_bushes_vines",
    "pack_20_cacti_almirah_tunnels_igloo_world",
    "pack_21_trains_stations_navy_aircraft_weapons",
    "pack_22_factories_railway_tracks",
    "pack_23_hitech_futuristic_city",
    "pack_24_ancient_armies_fighting_hordes",
    "pack_25_planet_earth_prithvi",
    "pack_26_anatomy_kachua_plants_science_lab",
    "pack_27_zaOgZ2_rajput_anthem_characters",
]


def merge_catalog():
    all_entries = []
    for fn in sorted(os.listdir(CAT_DIR)):
        if fn.endswith(".json"):
            try:
                all_entries.extend(json.load(open(os.path.join(CAT_DIR, fn), encoding="utf-8")))
            except Exception as e:
                print(f"Warn reading {fn}: {e}")
    out_cat = os.path.join(VAULT_ROOT, "asset_catalog.json")
    with open(out_cat, "w", encoding="utf-8") as f:
        json.dump({"version": "1.0", "total_assets": len(all_entries), "assets": all_entries}, f, ensure_ascii=False, indent=2)
    print(f"📚 MASTER ASSET CATALOG SAVED: {out_cat} ({len(all_entries)} searchable 3D assets!)", flush=True)


def main():
    t_all = time.time()
    # Optional CLI subset e.g. --only pack_01_nature,pack_02_architecture
    only_arg = None
    for a in sys.argv:
        if a.startswith("--only="):
            only_arg = set(a.split("=", 1)[1].split(","))

    for mod_name in PACK_MODULES:
        if only_arg and mod_name not in only_arg:
            continue
        t0 = time.time()
        print(f"\n==================== BUILDING {mod_name} ====================", flush=True)
        try:
            mod = importlib.import_module(mod_name)
            mod.build_pack()
            print(f"✅ FINISHED {mod_name} in {time.time() - t0:.1f}s", flush=True)
        except Exception as e:
            import traceback
            print(f"❌ ERROR in {mod_name}: {e}", flush=True)
            traceback.print_exc()

    merge_catalog()
    print(f"\n🎉 ALL VAULT PACKS COMPLETED in {(time.time() - t_all) / 60:.1f} min!", flush=True)


if __name__ == "__main__":
    main()
