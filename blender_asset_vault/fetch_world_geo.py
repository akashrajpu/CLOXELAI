"""Fetch Natural Earth World Countries GeoJSON + Indian States GeoJSON into blender_asset_vault/maps/."""
import json
import os
import requests

MAPS_DIR = "/Users/mrakash/Desktop/CATELL/blender_asset_vault/maps"
os.makedirs(MAPS_DIR, exist_ok=True)

SOURCES = [
    (
        "world_countries.geojson",
        [
            "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson",
            "https://raw.githubusercontent.com/datasets/geo-countries/master/data/countries.geojson",
        ],
    ),
    (
        "india_states.geojson",
        [
            "https://raw.githubusercontent.com/geohacker/india/master/state/india_state.geojson",
            "https://raw.githubusercontent.com/Subhash9325/GeoJson-Data-of-Indian-States/master/Indian_States",
        ],
    ),
]


def main():
    for fname, urls in SOURCES:
        out_p = os.path.join(MAPS_DIR, fname)
        if os.path.exists(out_p) and os.path.getsize(out_p) > 50000:
            print(f"Cached: {out_p} ({os.path.getsize(out_p)} bytes)")
            continue
        ok = False
        for u in urls:
            try:
                print(f"Downloading {fname} from {u}...", flush=True)
                r = requests.get(u, timeout=60)
                if r.status_code == 200 and len(r.content) > 50000:
                    data = r.json()
                    with open(out_p, "w", encoding="utf-8") as f:
                        json.dump(data, f)
                    print(f"Saved {fname}: {len(r.content)} bytes, features={len(data.get('features', []))}")
                    ok = True
                    break
            except Exception as e:
                print(f"Warn {u}: {e}")
        if not ok:
            print(f"Failed all URLs for {fname}")


if __name__ == "__main__":
    main()
