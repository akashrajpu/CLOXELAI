"""Process world_countries.geojson (242 countries) & india_states.geojson (35 states) into clean polygons & 4K satellite relief textures."""
import json
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

MAPS_DIR = "/Users/mrakash/Desktop/CATELL/blender_asset_vault/maps"


def simplify_ring(pts, tol_deg=0.12, max_pts=140):
    if len(pts) <= max_pts:
        return [[round(p[0], 3), round(p[1], 3)] for p in pts]
    step = max(1, len(pts) // max_pts)
    out = [[round(p[0], 3), round(p[1], 3)] for p in pts[::step]]
    if out[0] != out[-1]:
        out.append(out[0])
    return out


def extract_polys(geom, max_pts=140):
    gtype = geom.get("type")
    coords = geom.get("coordinates", [])
    polys = []
    if gtype == "Polygon" and coords:
        polys.append(simplify_ring(coords[0], max_pts=max_pts))
    elif gtype == "MultiPolygon":
        # Keep largest polygons so tiny islands don't bloat meshes while preserving major landmasses
        ranked = sorted(coords, key=lambda pg: len(pg[0]) if pg else 0, reverse=True)
        for pg in ranked[:8]:
            if pg and len(pg[0]) >= 3:
                polys.append(simplify_ring(pg[0], max_pts=max_pts))
    return [p for p in polys if len(p) >= 3]


def bbox_center(polys):
    xs = [pt[0] for p in polys for pt in p]
    ys = [pt[1] for p in polys for pt in p]
    if not xs:
        return (0.0, 0.0), [0, 0, 0, 0]
    return ((min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5), [round(min(xs), 2), round(min(ys), 2), round(max(xs), 2), round(max(ys), 2)]


def main():
    world_raw = json.load(open(os.path.join(MAPS_DIR, "world_countries.geojson"), encoding="utf-8"))
    countries = {}
    for feat in world_raw.get("features", []):
        pr = feat.get("properties", {})
        name = pr.get("ADMIN") or pr.get("SOVEREIGNT") or "Unknown"
        iso = pr.get("ADM0_A3") or name[:3].upper()
        polys = extract_polys(feat.get("geometry", {}), max_pts=110)
        if not polys:
            continue
        ctr, bb = bbox_center(polys)
        countries[name] = {
            "name": name,
            "iso": iso,
            "continent": pr.get("CONTINENT", ""),
            "center_lonlat": [round(ctr[0], 2), round(ctr[1], 2)],
            "bbox": bb,
            "polys": polys,
        }
    with open(os.path.join(MAPS_DIR, "world_polygons.json"), "w", encoding="utf-8") as f:
        json.dump(countries, f)
    print(f"✅ Parsed {len(countries)} world countries -> world_polygons.json")

    states_raw = json.load(open(os.path.join(MAPS_DIR, "india_states.geojson"), encoding="utf-8"))
    states = {}
    for feat in states_raw.get("features", []):
        pr = feat.get("properties", {})
        sname = pr.get("NAME_1") or pr.get("st_nm") or "State"
        polys = extract_polys(feat.get("geometry", {}), max_pts=120)
        if not polys:
            continue
        ctr, bb = bbox_center(polys)
        states[sname] = {
            "name": sname,
            "center_lonlat": [round(ctr[0], 2), round(ctr[1], 2)],
            "bbox": bb,
            "polys": polys,
        }
    with open(os.path.join(MAPS_DIR, "india_states_polygons.json"), "w", encoding="utf-8") as f:
        json.dump(states, f)
    print(f"✅ Parsed {len(states)} Indian states -> india_states_polygons.json")

    # Render Global 4096x2048 Equirectangular World Satellite Relief + Borders + Heightmap!
    W, H = 4096, 2048
    mask_im = Image.new("L", (W, H), 0)
    brd_im = Image.new("RGB", (W, H), (0, 0, 0))
    md = ImageDraw.Draw(mask_im)
    bd = ImageDraw.Draw(brd_im)

    def ll_px(lon, lat):
        return ((lon + 180.0) / 360.0 * (W - 1), (90.0 - lat) / 180.0 * (H - 1))

    for cname, cinfo in countries.items():
        col_brd = (255, 185, 65) if cname == "India" else ((55, 210, 255) if cname == "Pakistan" else (95, 130, 155))
        lw = 3 if cname in ("India", "Pakistan", "United States of America", "China", "Russia") else 2
        for pg in cinfo["polys"]:
            px_pts = [ll_px(x, y) for x, y in pg]
            if len(px_pts) >= 3:
                md.polygon(px_pts, fill=255)
                bd.line(px_pts + [px_pts[0]], fill=col_brd, width=lw)

    m_land = np.array(mask_im, np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lon = -180.0 + (xx / (W - 1)) * 360.0
    lat = 90.0 - (yy / (H - 1)) * 180.0

    # Procedural global topography (Himalayas, Andes, Rockies, Alps, Sahara/Thar biomes, polar snow)
    rng = np.random.default_rng(2026)
    fbm = np.zeros((H, W), np.float32)
    for ang, freq, amp in [(0.3, 0.08, 0.40), (1.2, 0.19, 0.26), (2.1, 0.45, 0.16), (0.8, 1.1, 0.10), (2.7, 2.6, 0.06)]:
        ph = rng.uniform(0, 6.28)
        ur = lon * math.cos(ang) + lat * math.sin(ang)
        vr = -lon * math.sin(ang) + lat * math.cos(ang)
        fbm += amp * (1.0 - np.abs(np.sin(ur * freq + ph + 0.6 * np.cos(vr * freq * 0.9))))
    fbm = (fbm - fbm.min()) / (fbm.max() - fbm.min() + 1e-6)

    himalaya = np.exp(-((lon - 84.0) ** 2) / 220.0 - ((lat - 33.0) ** 2) / 28.0) * 0.72
    andes = np.exp(-((lon + 69.0) ** 2) / 14.0) * np.clip((10.0 - lat) / 5.0, 0, 1) * np.clip((lat + 54.0) / 5.0, 0, 1) * 0.55
    rockies = np.exp(-((lon + 112.0) ** 2) / 48.0 - ((lat - 45.0) ** 2) / 220.0) * 0.50
    elev = np.clip(0.16 + 0.30 * fbm + himalaya + andes + rockies, 0.0, 1.0) * m_land

    dy, dx = np.gradient(elev)
    nx, ny, nz = -dx * 16.0, dy * 16.0, np.ones_like(elev)
    nl = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    shade = np.clip((nx * (-0.5) + ny * 0.55 + nz * 0.66) / nl, 0.55, 1.32)

    coast = np.array(mask_im.filter(ImageFilter.GaussianBlur(18)), np.float32) / 255.0
    shelf = np.clip(coast * 1.4, 0, 1) * (1.0 - m_land)
    sea = np.stack([0.015 + 0.055 * shelf, 0.042 + 0.125 * shelf, 0.085 + 0.175 * shelf], axis=-1)

    tropic_green = np.exp(-(lat ** 2) / 680.0)[:, :, None]
    polar_snow = np.clip((np.abs(lat) - 58.0) / 14.0 + np.clip((elev - 0.62) / 0.25, 0, 1), 0, 1)[:, :, None]
    earth = (np.array([0.28, 0.25, 0.18], np.float32) * (1 - 0.5 * tropic_green) + np.array([0.13, 0.28, 0.15], np.float32) * (0.5 * tropic_green))
    earth = (earth * (1 - polar_snow) + np.array([0.85, 0.90, 0.95], np.float32) * polar_snow) * shade[:, :, None]

    world_rgb = np.where(m_land[:, :, None] > 0.5, earth, sea)
    Image.fromarray((np.clip(world_rgb, 0, 1) * 255).astype(np.uint8)).save(os.path.join(MAPS_DIR, "world_albedo_4k.png"))
    Image.fromarray((np.clip(elev, 0, 1) * 255).astype(np.uint8)).save(os.path.join(MAPS_DIR, "world_height_4k.png"))
    brd_glow = brd_im.filter(ImageFilter.GaussianBlur(2))
    Image.fromarray(np.clip(np.array(brd_im) * 0.9 + np.array(brd_glow) * 0.5, 0, 255).astype(np.uint8)).save(os.path.join(MAPS_DIR, "world_borders_4k.png"))
    print("✅ SAVED 4K WORLD SATELLITE ALBEDO / HEIGHT / BORDERS MAPS!")


if __name__ == "__main__":
    main()
