"""
asset_vault_loader.py - Instant Keyword Search & Drop-In Blender Spawner for CATELL 3D Asset Vault.
==================================================================================================
Usage in CLI (keyword search):
  python3 /Users/mrakash/Desktop/CATELL/blender_asset_vault/asset_vault_loader.py "statue of unity"
  python3 /Users/mrakash/Desktop/CATELL/blender_asset_vault/asset_vault_loader.py "gaye"

Usage inside any Blender Python script:
  import sys; sys.path.insert(0, "/Users/mrakash/Desktop/CATELL/blender_asset_vault")
  import asset_vault_loader as vault
  hits = vault.search("peepal tree")
  obj = vault.spawn("PeepalTree", target_col, loc=(3.0, 2.0, 0.0), scale=1.1)
  arm = vault.spawn_human("Human_woman_saree", target_col, loc=(0, 0, 0), cloth_color=(0.8, 0.1, 0.15))
  c_obj = vault.spawn_country("Japan", target_col, highlight=(1.0, 0.78, 0.2))
"""
import json
import os
import sys
from typing import Any, Dict, List, Optional

VAULT_ROOT = os.path.dirname(os.path.abspath(__file__))
CATALOG_PATH = os.path.join(VAULT_ROOT, "asset_catalog.json")
PACKS_DIR = os.path.join(VAULT_ROOT, "packs")

_CATALOG_CACHE: Optional[List[Dict[str, Any]]] = None


def load_catalog() -> List[Dict[str, Any]]:
    global _CATALOG_CACHE
    if _CATALOG_CACHE is not None:
        return _CATALOG_CACHE
    if not os.path.exists(CATALOG_PATH):
        return []
    data = json.load(open(CATALOG_PATH, encoding="utf-8"))
    _CATALOG_CACHE = data.get("assets", [])
    return _CATALOG_CACHE


def search(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Search English + Hindi/Hinglish keywords across all 10 packs, landmarks & 242+35 maps."""
    tokens = [t.strip().lower() for t in (query or "").replace(",", " ").split() if t.strip()]
    if not tokens:
        return load_catalog()[:limit]
    scored = []
    for item in load_catalog():
        hay = " ".join([
            item.get("id", ""),
            item.get("category", ""),
            item.get("country_name", ""),
            item.get("state_name", ""),
            " ".join(item.get("keywords", [])),
        ]).lower()
        score = 0
        for tok in tokens:
            if tok == item.get("id", "").lower():
                score += 10
            elif tok in item.get("keywords", []):
                score += 5
            elif tok in hay:
                score += 2
        if score > 0:
            scored.append((score, item))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    return [it for _, it in scored[:limit]]


def _get_bpy():
    import bpy
    return bpy


def spawn(asset_id: str, target_col=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Append an object or collection from its .blend pack cleanly and place at (loc, rot, scale)."""
    bpy = _get_bpy()
    if target_col is None:
        target_col = bpy.context.scene.collection

    matches = [a for a in load_catalog() if a["id"].lower() == asset_id.lower()]
    if not matches:
        hits = search(asset_id, limit=1)
        if not hits:
            raise KeyError(f"Asset '{asset_id}' not found in CATELL 3D Asset Vault.")
        matches = [hits[0]]
    entry = matches[0]
    blend_path = os.path.join(PACKS_DIR, entry["pack"])
    aid = entry["id"]

    # Try object append first, then collection append (for rigged MakeHuman humans)
    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        if aid in data_from.objects:
            data_to.objects = [aid]
            is_col = False
        elif aid in data_from.collections:
            data_to.collections = [aid]
            is_col = True
        else:
            raise KeyError(f"Symbol '{aid}' missing inside {blend_path}")

    if not is_col:
        obj = data_to.objects[0]
        target_col.objects.link(obj)
        obj.location = loc
        obj.rotation_euler = rot
        obj.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
        return obj

    src_col = data_to.collections[0]
    target_col.children.link(src_col)
    root_arm = next((o for o in src_col.objects if o.type == "ARMATURE"), None)
    anchor = root_arm or (src_col.objects[0] if src_col.objects else None)
    if anchor:
        anchor.location = loc
        anchor.rotation_euler = rot
        anchor.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    return anchor or src_col


def spawn_human(human_id: str, target_col=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, cloth_color=None):
    """Spawn a rigged MakeHuman character and optionally re-tint its outfit color cleanly."""
    arm = spawn(human_id, target_col=target_col, loc=loc, rot=rot, scale=scale)
    if cloth_color and hasattr(arm, "children"):
        for ch in arm.children:
            if any(k in ch.name.lower() for k in ("suit", "sari", "coat", "tunic", "dress", "sweater", "jeans", "tee")):
                for mat in ch.data.materials:
                    if mat and mat.use_nodes:
                        bs = mat.node_tree.nodes.get("Principled BSDF")
                        if bs and "Base Color" in bs.inputs:
                            bs.inputs["Base Color"].default_value = (*cloth_color[:3], 1.0)
    return arm


def spawn_country(country_name: str, target_col=None, loc=(0, 0, 0), scale=1.0, highlight=None):
    """Spawn any country 3D extruded slab from Pack 10 and optionally recolor/glow it."""
    bpy = _get_bpy()
    hits = [a for a in search(country_name, limit=10) if a.get("category") == "country_map"]
    if not hits:
        raise KeyError(f"Country '{country_name}' not found in vault.")
    obj = spawn(hits[0]["id"], target_col=target_col, loc=loc, scale=scale)
    if highlight and obj and obj.type == "MESH":
        m = bpy.data.materials.new(f"Hi_{hits[0]['id']}")
        m.use_nodes = True
        bs = m.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (*highlight[:3], 1.0)
        if "Emission Color" in bs.inputs:
            bs.inputs["Emission Color"].default_value = (*highlight[:3], 1.0)
            bs.inputs["Emission Strength"].default_value = 1.6
        obj.data.materials.clear()
        obj.data.materials.append(m)
    return obj


def spawn_state(state_name: str, target_col=None, loc=(0, 0, 0), scale=1.0):
    hits = [a for a in search(state_name, limit=10) if a.get("category") == "india_state_map"]
    if not hits:
        raise KeyError(f"Indian state '{state_name}' not found in vault.")
    return spawn(hits[0]["id"], target_col=target_col, loc=loc, scale=scale)


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    res = search(q, limit=15)
    print(f"Found {len(res)} matches for '{q}' (total indexed={len(load_catalog())}):")
    for r in res:
        print(f"  - {r['id']} [{r['category']}] ({r['pack']}) | keywords={r.get('keywords', [])[:6]}")
