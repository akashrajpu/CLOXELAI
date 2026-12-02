"""
ae_code_vault.py - Self-Growing Keyword-Indexed After Effects Code Repository
=============================================================================
Every time Gemini generates validated Python code for Motion After Effects,
this module decomposes ("sectors") the code into modular, labeled parts:
  1. `sectors.historical_archive`
  2. `sectors.tech_ai_space`
  3. `sectors.geopolitics_comparison`
  4. `sectors.biography_portrait`
  5. `sectors.question_climax`
  6. `sectors.general_documentary`
  7. `asset_search_blueprints`  (Pinterest cutout / photo / video search snippets)
  8. `fx_motion_presets`        (Camera zoom, color filter, entrance, SFX combos)
  9. `full_scripts`             (Complete generated Python scripts)
 10. `keyword_index`            (Fast keyword -> block IDs mapping)

All stored cleanly in a single repository file: `ae_code_library.json`
and synced automatically to GitHub (via local git commit/push when `.git` is
writable, or via GitHub Contents REST API when `GITHUB_TOKEN` is set on Render).
"""

import os
import re
import json
import time
import base64
import hashlib
import threading
import subprocess
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

import requests

VAULT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ae_code_library.json")
_VAULT_LOCK = threading.Lock()
_GIT_SYNC_LOCK = threading.Lock()

_STOPWORDS = {
    "the", "and", "for", "with", "from", "into", "this", "that", "will", "are",
    "was", "were", "have", "has", "had", "not", "but", "what", "who", "when",
    "where", "why", "how", "high", "resolution", "isolated", "cutout", "png",
    "jpg", "mp4", "background", "transparent", "cinematic", "dramatic", "video",
    "photo", "image", "scene", "में", "ने", "की", "के", "को", "का", "से", "है",
    "हैं", "था", "थी", "और", "पर", "एक", "यह", "वह", "बाद", "सिर्फ", "इतना",
    "वाले", "होगा", "बनेगा", "दुनिया", "अपनी", "लिए", "कर", "रही", "हुई",
}


def _empty_vault() -> Dict[str, Any]:
    return {
        "schema_version": "1.0",
        "description": "Keyword-indexed, sectored After Effects Python code library built from Gemini generations.",
        "updated_at": "",
        "stats": {
            "total_full_scripts": 0,
            "total_scene_sectors": 0,
            "total_asset_blueprints": 0,
            "total_fx_presets": 0,
            "total_keywords": 0,
        },
        "keyword_index": {},
        "sectors": {
            "historical_archive": [],
            "tech_ai_space": [],
            "geopolitics_comparison": [],
            "biography_portrait": [],
            "question_climax": [],
            "general_documentary": [],
        },
        "asset_search_blueprints": [],
        "fx_motion_presets": [],
        "full_scripts": [],
    }


def load_vault() -> Dict[str, Any]:
    if os.path.exists(VAULT_FILE):
        try:
            with open(VAULT_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and "sectors" in data:
                return data
        except Exception as e:
            print(f"⚠️ [AE Code Vault] Load warning: {e}")
    return _empty_vault()


def _save_vault_atomic(vault: Dict[str, Any]) -> None:
    vault["updated_at"] = datetime.now(timezone.utc).isoformat()
    total_scenes = sum(len(v) for v in vault.get("sectors", {}).values() if isinstance(v, list))
    vault["stats"] = {
        "total_full_scripts": len(vault.get("full_scripts", [])),
        "total_scene_sectors": total_scenes,
        "total_asset_blueprints": len(vault.get("asset_search_blueprints", [])),
        "total_fx_presets": len(vault.get("fx_motion_presets", [])),
        "total_keywords": len(vault.get("keyword_index", {})),
    }
    tmp_path = f"{VAULT_FILE}.tmp.{os.getpid()}"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(vault, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, VAULT_FILE)


def _extract_keywords(*texts: str) -> List[str]:
    kws = []
    seen = set()
    for t in texts:
        if not t:
            continue
        # Extract English alphanumeric words + Devanagari words + 4-digit years
        tokens = re.findall(r"[a-zA-Z0-9]+|[\u0900-\u097F]+", str(t).lower())
        for tok in tokens:
            if len(tok) < 2 or tok in _STOPWORDS:
                continue
            if tok not in seen:
                seen.add(tok)
                kws.append(tok)
    return kws[:35]


def _classify_sector(scene: Dict[str, Any], scene_assets: List[Dict[str, Any]], is_last: bool) -> str:
    combined = " ".join([
        str(scene.get("narration_text", "")),
        str(scene.get("headline", "")),
        str(scene.get("kicker", "")),
        str(scene.get("bg_text", "")),
        str(scene.get("year_badge", "")),
        str(scene.get("bg_style", "")),
        " ".join(str(a.get("pinterest_query", "")) for a in scene_assets),
    ]).lower()

    if is_last or any(w in combined for w in ["?", "सवाल", "कौन", "question", "future", "rule", "lead", "climax", "superpower"]):
        if "?" in str(scene.get("narration_text", "")) or "सवाल" in combined or "question" in combined or "who will" in combined:
            return "question_climax"

    if len([a for a in scene_assets if a.get("media_type") == "cutout"]) >= 2 or any(
        w in combined for w in [" vs ", "compare", "conflict", "superpower", "महाशक्ति"]
    ):
        return "geopolitics_comparison"

    if any(w in combined for w in ["ai", "space", "isro", "rocket", "tech", "robot", "chip", "neural", "digital", "cyber", "अंतरिक्ष", "एआई"]):
        return "tech_ai_space"

    if any(w in combined for w in ["america", "usa", "modi", "biden", "geopolitic", "government", "diplomacy"]):
        if not any(w in combined for w in ["1776", "1947", "history", "independence", "आज़ादी", "गुलामी", "इतिहास"]):
            return "geopolitics_comparison"

    if scene.get("bg_style") in ("parchment_paper", "vintage_newspaper") or any(
        w in combined for w in ["1776", "1947", "history", "ancient", "independence", "empire", "आज़ादी", "गुलामी", "इतिहास", "सदियों"]
    ):
        return "historical_archive"

    if any(a.get("role") == "hero_cutout" for a in scene_assets):
        return "biography_portrait"

    return "general_documentary"


def _describe_scene_purpose(scene: Dict[str, Any], scene_assets: List[Dict[str, Any]], sector: str) -> str:
    media_types = "+".join(sorted({str(a.get("media_type", "photo")) for a in scene_assets})) or "canvas"
    return (
        f"[{sector}] {scene.get('bg_style', 'dark_cosmic')} canvas + "
        f"{scene.get('filter', 'teal_orange')} grade + "
        f"{scene.get('camera_motion', 'dolly_push_in')} camera + "
        f"{scene.get('entrance', 'pop_bottom')} ({media_types}) + "
        f"{scene.get('sfx', 'whoosh')} SFX"
    )


def _index_keywords(vault: Dict[str, Any], keywords: List[str], block_id: str) -> None:
    idx_map = vault.setdefault("keyword_index", {})
    for kw in keywords:
        lst = idx_map.setdefault(kw, [])
        if block_id not in lst:
            lst.append(block_id)


def _merge_vaults(local_v: Dict[str, Any], remote_v: Dict[str, Any]) -> Dict[str, Any]:
    """Merges remote GitHub vault blocks into local vault without duplicates."""
    if not isinstance(remote_v, dict) or "sectors" not in remote_v:
        return local_v

    # 1. Merge sectors
    for sec_name, remote_list in (remote_v.get("sectors") or {}).items():
        if not isinstance(remote_list, list):
            continue
        loc_list = local_v.setdefault("sectors", {}).setdefault(sec_name, [])
        loc_ids = {b.get("block_id") for b in loc_list if isinstance(b, dict)}
        for blk in remote_list:
            if isinstance(blk, dict) and blk.get("block_id") not in loc_ids:
                loc_list.append(blk)
                loc_ids.add(blk.get("block_id"))

    # 2. Merge asset_search_blueprints
    loc_bps = local_v.setdefault("asset_search_blueprints", [])
    loc_bp_ids = {b.get("blueprint_id") for b in loc_bps if isinstance(b, dict)}
    for bp in (remote_v.get("asset_search_blueprints") or []):
        if isinstance(bp, dict) and bp.get("blueprint_id") not in loc_bp_ids:
            loc_bps.append(bp)
            loc_bp_ids.add(bp.get("blueprint_id"))

    # 3. Merge fx_motion_presets
    loc_fxs = local_v.setdefault("fx_motion_presets", [])
    loc_fx_ids = {f.get("preset_id") for f in loc_fxs if isinstance(f, dict)}
    for fx in (remote_v.get("fx_motion_presets") or []):
        if isinstance(fx, dict) and fx.get("preset_id") not in loc_fx_ids:
            loc_fxs.append(fx)
            loc_fx_ids.add(fx.get("preset_id"))

    # 4. Merge full_scripts
    loc_scripts = local_v.setdefault("full_scripts", [])
    loc_hashes = {s.get("code_hash") for s in loc_scripts if isinstance(s, dict)}
    for sc in (remote_v.get("full_scripts") or []):
        if isinstance(sc, dict) and sc.get("code_hash") not in loc_hashes:
            loc_scripts.append(sc)
            loc_hashes.add(sc.get("code_hash"))

    # 5. Merge keyword_index
    loc_kw = local_v.setdefault("keyword_index", {})
    for kw, bids in (remote_v.get("keyword_index") or {}).items():
        if not isinstance(bids, list):
            continue
        cur = loc_kw.setdefault(kw, [])
        for bid in bids:
            if bid not in cur:
                cur.append(bid)

    return local_v


def _sync_github_via_api(commit_message: str) -> bool:
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN") or os.getenv("GIT_TOKEN")
    if not token or not os.path.exists(VAULT_FILE):
        return False

    repos_env = os.getenv("GITHUB_REPO", "").strip()
    candidate_repos = [r.strip() for r in repos_env.split(",") if r.strip()] if repos_env else [
        "aakash7911/olama_cloxel",
        "akashrajpu/CLOXELAI",
    ]

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }

    pushed_any = False
    for repo in candidate_repos:
        url = f"https://api.github.com/repos/{repo}/contents/ae_code_library.json"
        try:
            get_r = requests.get(url, headers=headers, timeout=15)
            sha = None
            if get_r.status_code == 200:
                meta = get_r.json()
                sha = meta.get("sha")
                remote_raw = meta.get("content", "")
                if remote_raw:
                    try:
                        remote_json = json.loads(base64.b64decode(remote_raw).decode("utf-8"))
                        with _VAULT_LOCK:
                            merged = _merge_vaults(load_vault(), remote_json)
                            _save_vault_atomic(merged)
                    except Exception:
                        pass

            with _VAULT_LOCK:
                with open(VAULT_FILE, "rb") as f:
                    encoded = base64.b64encode(f.read()).decode("ascii")

            payload = {
                "message": commit_message,
                "content": encoded,
                "branch": "main",
            }
            if sha:
                payload["sha"] = sha
            put_r = requests.put(url, headers=headers, json=payload, timeout=25)
            if put_r.status_code in (200, 201):
                print(f"☁️ [AE Code Vault] Synced ae_code_library.json to GitHub ({repo}) via API!")
                pushed_any = True
            else:
                print(f"⚠️ [AE Code Vault] GitHub API sync notice ({repo}): HTTP {put_r.status_code}")
        except Exception as e:
            print(f"⚠️ [AE Code Vault] GitHub API error ({repo}): {e}")
    return pushed_any


def _sync_github_via_git(commit_message: str) -> bool:
    repo_root = os.path.dirname(os.path.abspath(__file__))
    if not os.path.isdir(os.path.join(repo_root, ".git")):
        return False
    if os.getenv("AE_VAULT_AUTO_GIT_PUSH", "true").lower() in ("0", "false", "no"):
        return False

    with _GIT_SYNC_LOCK:
        try:
            subprocess.run(["git", "-C", repo_root, "add", "ae_code_library.json"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
            diff_check = subprocess.run(["git", "-C", repo_root, "diff", "--cached", "--quiet", "ae_code_library.json"], timeout=10)
            if diff_check.returncode == 0:
                return True  # Nothing changed
            subprocess.run(["git", "-C", repo_root, "commit", "-m", commit_message, "--", "ae_code_library.json"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
            for remote in ["origin", "cloxelai"]:
                res = subprocess.run(["git", "-C", repo_root, "push", remote, "main"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
                if res.returncode == 0:
                    print(f"☁️ [AE Code Vault] Pushed ae_code_library.json to remote '{remote}'!")
            return True
        except Exception as e:
            print(f"⚠️ [AE Code Vault] Git sync notice: {e}")
            return False


def _async_sync_vault(topic: str, added_blocks: int) -> None:
    msg = f"vault: Store Gemini AE sectored code for '{topic[:40]}' (+{added_blocks} blocks)"
    if not _sync_github_via_api(msg):
        _sync_github_via_git(msg)


def store_gemini_ae_code(
    topic: str,
    code_str: str,
    assets: List[Dict[str, Any]],
    scenes: List[Dict[str, Any]],
    aspect_ratio: str = "9:16",
    model_name: str = "gemini",
    async_push: bool = True,
) -> Dict[str, Any]:
    """
    Parses Gemini's generated code into labeled modular sectors & keyword-indexed
    reusable parts, saves to `ae_code_library.json`, and syncs to GitHub.
    """
    code_hash = hashlib.sha256((code_str or "").encode("utf-8")).hexdigest()[:16]
    assets_by_id = {str(a.get("id")): a for a in (assets or []) if isinstance(a, dict) and a.get("id")}

    with _VAULT_LOCK:
        vault = load_vault()
        existing_hashes = {s.get("code_hash") for s in vault.get("full_scripts", [])}
        added_blocks = 0

        # 1. Sector every scene & its asset blueprints with rich keywords & purpose
        for idx, sc in enumerate(scenes or []):
            if not isinstance(sc, dict):
                continue
            sc_refs = sc.get("assets", [])
            sc_assets = []
            for ref in sc_refs:
                aid = ref.get("id") if isinstance(ref, dict) else str(ref)
                if aid in assets_by_id:
                    a_copy = dict(assets_by_id[aid])
                    # Normalize path to relative filename template for reuse
                    a_copy["path_template"] = f"MEDIA/{os.path.basename(str(a_copy.get('path', 'asset.jpg')))}"
                    a_copy.pop("path", None)
                    sc_assets.append(a_copy)

            sector_name = _classify_sector(sc, sc_assets, is_last=(idx == len(scenes) - 1))
            purpose = _describe_scene_purpose(sc, sc_assets, sector_name)
            kws = _extract_keywords(
                topic,
                sc.get("narration_text", ""),
                sc.get("headline", ""),
                sc.get("kicker", ""),
                sc.get("bg_text", ""),
                sc.get("year_badge", ""),
                sc.get("callout_label", ""),
                sc.get("bg_style", ""),
                sc.get("filter", ""),
                sc.get("camera_motion", ""),
                " ".join(a.get("pinterest_query", "") for a in sc_assets),
            )

            # Deterministic fingerprint for deduplicating identical scene choreographies
            sig_payload = json.dumps({
                "sector": sector_name,
                "bg_style": sc.get("bg_style"),
                "filter": sc.get("filter"),
                "camera_motion": sc.get("camera_motion"),
                "bg_text": sc.get("bg_text"),
                "headline": sc.get("headline"),
                "queries": [a.get("pinterest_query") for a in sc_assets],
            }, sort_keys=True, ensure_ascii=False)
            block_id = f"sec_{hashlib.md5(sig_payload.encode('utf-8')).hexdigest()[:10]}"

            sector_list = vault.setdefault("sectors", {}).setdefault(sector_name, [])
            if not any(b.get("block_id") == block_id for b in sector_list):
                clean_scene_template = {
                    k: v for k, v in sc.items() if k not in ("scene_index",)
                }
                snippet_py = (
                    f"# PURPOSE: {purpose}\n"
                    f"# KEYWORDS: {', '.join(kws[:12])}\n"
                    f"SCENE_ASSETS = {json.dumps(sc_assets, ensure_ascii=False, indent=2)}\n"
                    f"SCENE_CONFIG = {json.dumps(clean_scene_template, ensure_ascii=False, indent=2)}\n"
                )
                sector_list.append({
                    "block_id": block_id,
                    "sector": sector_name,
                    "purpose": purpose,
                    "topic": topic,
                    "aspect_ratio": aspect_ratio,
                    "keywords": kws,
                    "scene_choreography": clean_scene_template,
                    "asset_blueprints": sc_assets,
                    "reusable_python_snippet": snippet_py,
                    "created_at": datetime.now(timezone.utc).isoformat(),
                })
                _index_keywords(vault, kws, block_id)
                added_blocks += 1

            # 2. Store standalone reusable Asset Search Blueprints (for Pinterest/Cutouts)
            for a_bp in sc_assets:
                bp_sig = f"{a_bp.get('media_type')}|{a_bp.get('pinterest_query')}"
                bp_id = f"asset_{hashlib.md5(bp_sig.encode('utf-8')).hexdigest()[:10]}"
                if not any(x.get("blueprint_id") == bp_id for x in vault.setdefault("asset_search_blueprints", [])):
                    bp_kws = _extract_keywords(topic, a_bp.get("pinterest_query", ""), a_bp.get("fallback_query", ""), a_bp.get("media_type", ""), a_bp.get("role", ""))
                    vault["asset_search_blueprints"].append({
                        "blueprint_id": bp_id,
                        "purpose": f"Pinterest {a_bp.get('media_type', 'photo').upper()} blueprint ({a_bp.get('role', 'bg_media')})",
                        "media_type": a_bp.get("media_type"),
                        "role": a_bp.get("role"),
                        "pinterest_query": a_bp.get("pinterest_query"),
                        "fallback_query": a_bp.get("fallback_query"),
                        "keywords": bp_kws,
                    })
                    _index_keywords(vault, bp_kws, bp_id)

            # 3. Store standalone reusable FX & Camera Motion Preset
            fx_sig = f"{sc.get('bg_style')}|{sc.get('filter')}|{sc.get('camera_motion')}|{sc.get('entrance')}|{sc.get('sfx')}|{sc.get('transition_out')}"
            fx_id = f"fx_{hashlib.md5(fx_sig.encode('utf-8')).hexdigest()[:10]}"
            if not any(x.get("preset_id") == fx_id for x in vault.setdefault("fx_motion_presets", [])):
                fx_kws = _extract_keywords(sector_name, sc.get("bg_style", ""), sc.get("filter", ""), sc.get("camera_motion", ""), sc.get("entrance", ""), sc.get("sfx", ""))
                vault["fx_motion_presets"].append({
                    "preset_id": fx_id,
                    "purpose": f"After Effects preset for {sector_name}: {sc.get('bg_style')} + {sc.get('camera_motion')} + {sc.get('filter')}",
                    "bg_style": sc.get("bg_style"),
                    "filter": sc.get("filter"),
                    "camera_motion": sc.get("camera_motion"),
                    "zoom_range": sc.get("zoom_range"),
                    "entrance": sc.get("entrance"),
                    "frame_style": sc.get("frame_style"),
                    "sfx": sc.get("sfx"),
                    "transition_out": sc.get("transition_out"),
                    "keywords": fx_kws,
                })
                _index_keywords(vault, fx_kws, fx_id)

        # 4. Store the full Gemini Python script with normalized media paths
        if code_hash not in existing_hashes:
            script_kws = _extract_keywords(topic, " ".join(s.get("narration_text", "") for s in (scenes or [])))
            # Normalize job-specific temp paths inside stored code to clean relative MEDIA/ paths
            portable_code = re.sub(r"(['\"])[^'\"]*?/MEDIA/", r"\1MEDIA/", code_str or "")
            vault.setdefault("full_scripts", []).append({
                "script_id": f"script_{code_hash[:10]}",
                "code_hash": code_hash,
                "topic": topic,
                "aspect_ratio": aspect_ratio,
                "model": model_name,
                "scene_count": len(scenes or []),
                "asset_count": len(assets or []),
                "keywords": script_kws,
                "python_code": portable_code,
                "created_at": datetime.now(timezone.utc).isoformat(),
            })
            _index_keywords(vault, script_kws, f"script_{code_hash[:10]}")

        _save_vault_atomic(vault)
        print(f"💾 [AE Code Vault] Stored +{added_blocks} new sectored blocks for '{topic}' in ae_code_library.json (Total sectors: {vault['stats']['total_scene_sectors']}, Keywords: {vault['stats']['total_keywords']})")

    if async_push and (added_blocks > 0 or code_hash not in existing_hashes):
        threading.Thread(target=_async_sync_vault, args=(topic, added_blocks), daemon=True).start()

    return vault["stats"]


def lookup_local_ae_code_blocks(query_text: str, limit: int = 5) -> List[Dict[str, Any]]:
    """
    Searches `ae_code_library.json` by keyword overlap for future local-first code assembly.
    """
    q_kws = set(_extract_keywords(query_text))
    if not q_kws:
        return []
    vault = load_vault()
    scores: Dict[str, int] = {}
    idx_map = vault.get("keyword_index", {})
    for kw in q_kws:
        for bid in idx_map.get(kw, []):
            if str(bid).startswith("sec_"):
                scores[bid] = scores.get(bid, 0) + 1
    if not scores:
        return []

    block_lookup = {}
    for sec_list in vault.get("sectors", {}).values():
        for b in sec_list:
            block_lookup[b.get("block_id")] = b

    ranked_ids = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)[:limit]
    return [block_lookup[bid] for bid in ranked_ids if bid in block_lookup]
