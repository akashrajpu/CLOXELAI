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
        "schema_version": "1.1",
        "description": "Keyword & sentiment-indexed After Effects Python code library built from Gemini generations.",
        "updated_at": "",
        "stats": {
            "total_full_scripts": 0,
            "total_scene_sectors": 0,
            "total_asset_blueprints": 0,
            "total_fx_presets": 0,
            "total_sentiment_fx": 0,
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
        "sentiment_fx_library": {},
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
                data.setdefault("sentiment_fx_library", {})
                return data
        except Exception as e:
            print(f"⚠️ [AE Code Vault] Load warning: {e}")
    return _empty_vault()


def _save_vault_atomic(vault: Dict[str, Any]) -> None:
    vault["updated_at"] = datetime.now(timezone.utc).isoformat()
    total_scenes = sum(len(v) for v in vault.get("sectors", {}).values() if isinstance(v, list))
    total_sent_fx = sum(len(v) for v in vault.get("sentiment_fx_library", {}).values() if isinstance(v, list))
    vault["stats"] = {
        "total_full_scripts": len(vault.get("full_scripts", [])),
        "total_scene_sectors": total_scenes,
        "total_asset_blueprints": len(vault.get("asset_search_blueprints", [])),
        "total_fx_presets": len(vault.get("fx_motion_presets", [])),
        "total_sentiment_fx": total_sent_fx,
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

    # 5. Merge sentiment_fx_library
    loc_sfx = local_v.setdefault("sentiment_fx_library", {})
    for sent, entries in (remote_v.get("sentiment_fx_library") or {}).items():
        if not isinstance(entries, list):
            continue
        cur_list = loc_sfx.setdefault(sent, [])
        cur_ids = {e.get("fx_id") for e in cur_list if isinstance(e, dict)}
        for ent in entries:
            if isinstance(ent, dict) and ent.get("fx_id") not in cur_ids:
                cur_list.append(ent)
                cur_ids.add(ent.get("fx_id"))

    # 6. Merge keyword_index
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
                    k: v for k, v in sc.items() if k not in ("scene_index",) and not callable(v)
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


# ---------------------------------------------------------------------------
# SENTIMENT + KEYWORD-INDEXED PYTHON AE FX CODE LEARNING SYSTEM
# ---------------------------------------------------------------------------

SENTIMENT_TAXONOMY: Dict[str, List[str]] = {
    "aggressive_hiphop": [
        "gun", "glock", "heater", "bullet", "shot", "invincible", "hater", "diss", "threat",
        "war", "blood", "maut", "kalla", "kaal", "fire", "gang", "mafia", "street", "drill",
        "hiphop", "rap", "trap", "beef", "rivalry", "boss", "flex", "cash", "car", "race",
        "sidhu", "moose", "thok", "lok", "ak", "fear", "nobody", "roar", "rage", "phonk",
    ],
    "royal_warrior": [
        "king", "queen", "crown", "kingdom", "throne", "warrior", "battle", "sword", "shoorveer",
        "maharana", "pratap", "shivaji", "empire", "army", "victory", "triumph", "legacy",
        "immortal", "history", "palace", "royal", "legend", "flag", "glory", "valour",
    ],
    "romantic_love": [
        "love", "ishq", "pyaar", "mohabbat", "dil", "heart", "ishq", "sohniye", "jaan",
        "romance", "romantic", "couple", "hug", "kiss", "smile", "eyes", "dream", "moon",
        "flower", "rose", "together", "forever", "fanniyar", "humsafar", "saathiya", "sweet",
    ],
    "sad_heartbreak": [
        "sad", "dard", "broken", "heartbreak", "tears", "aansu", "cry", "alone", "lonely",
        "bewafa", "dhokha", "juda", "judai", "yaad", "khamoshi", "pain", "miss", "lost",
        "rain", "dark", "empty", "goodbye", "scar", "betrayal", "tadap", "tanha", "gham",
    ],
    "hustle_motivational": [
        "hustle", "rise", "grind", "success", "dream", "work", "struggle", "never", "give",
        "survive", "strength", "power", "shine", "star", "top", "champion", "win", "goal",
        "speed", "295", "fame", "journey", "faith", "unstoppable", "focus", "future",
    ],
    "party_banger": [
        "party", "dance", "club", "dj", "night", "lights", "neon", "disco", "bass", "groove",
        "celebrate", "vibe", "weekend", "drink", "crowd", "concert", "stage", "festival",
    ],
    "devotional_spiritual": [
        "ram", "krishna", "shiv", "mahadev", "bhole", "hanuman", "guru", "god", "temple",
        "bhakti", "prayer", "aarti", "divine", "soul", "peace", "blessing", "faith", "om",
    ],
    "uk_drill_street": [
        "london", "uk", "drill", "night", "cam", "crt", "glitch", "cyber", "underground",
        "alley", "neon", "hood", "walk", "city", "midnight", "radar", "gps",
    ],
    "legacy_tribute": [
        "tribute", "chronicle", "newspaper", "archive", "memories", "polaroid", "vintage",
        "vinyl", "cassette", "classic", "retro", "history", "biography", "story", "1990",
    ],
}


def classify_song_sentiment(
    text: str,
    title: str = "",
    singer: str = "",
    song_mood: str = "",
) -> Tuple[str, List[str]]:
    """
    Classifies a lyric line, scene, or full song into a canonical sentiment
    plus extracted domain/visual keywords for AE style retrieval & learning.
    """
    combined = f"{title} {singer} {song_mood} {text}".lower()
    tokens = set(re.findall(r"[a-zA-Z0-9]+|[\u0900-\u097F]+", combined))

    mood_low = str(song_mood or "").lower().strip()
    scores: Dict[str, int] = {k: 0 for k in SENTIMENT_TAXONOMY}
    for sent, cues in SENTIMENT_TAXONOMY.items():
        for cue in cues:
            if cue in tokens or (len(cue) >= 4 and cue in combined):
                scores[sent] += 2 if cue in tokens else 1

    # Honor explicit mood hints strongly
    mood_bias = {
        "romantic": "romantic_love",
        "sad": "sad_heartbreak",
        "party": "party_banger",
        "devotional": "devotional_spiritual",
        "phonk": "aggressive_hiphop",
        "lofi": "sad_heartbreak",
        "acoustic": "romantic_love",
    }
    if mood_low in mood_bias:
        scores[mood_bias[mood_low]] += 3

    best_sent = max(scores.keys(), key=lambda s: scores[s])
    if scores[best_sent] <= 0:
        best_sent = mood_bias.get(mood_low, "hustle_motivational")

    kws = _extract_keywords(title, singer, song_mood, best_sent.replace("_", " "), text)
    return best_sent, kws


def store_song_ae_fx_code(
    song_title: str,
    singer: str,
    sentiment: str,
    fx_entries: List[Dict[str, Any]],
    async_push: bool = True,
) -> Dict[str, Any]:
    """
    Stores validated Python AE scene renderer functions (`def fx_...`) in `ae_code_library.json`
    under `sentiment_fx_library` with rich sentiment + visual keywords for cross-video learning,
    and syncs cleanly to GitHub.
    """
    if not fx_entries:
        return load_vault().get("stats", {})

    with _VAULT_LOCK:
        vault = load_vault()
        sfx_map = vault.setdefault("sentiment_fx_library", {})
        added = 0

        for ent in fx_entries:
            if not isinstance(ent, dict):
                continue
            fn_name = str(ent.get("fn_name", "")).strip()
            py_code = str(ent.get("python_code", "")).strip()
            if not fn_name or not py_code or "def " not in py_code:
                continue

            entry_sent = str(ent.get("sentiment") or sentiment or "general_song").strip()
            sent_list = sfx_map.setdefault(entry_sent, [])
            code_hash = hashlib.sha256(py_code.encode("utf-8")).hexdigest()[:12]
            fx_id = f"sfx_{fn_name}_{code_hash[:8]}"

            kws = _extract_keywords(
                song_title,
                singer,
                entry_sent.replace("_", " "),
                fn_name.replace("_", " "),
                " ".join(ent.get("mood_tags", []) or []),
                " ".join(ent.get("scene_cues", []) or []),
                " ".join(ent.get("keywords", []) or []),
            )

            existing = next((x for x in sent_list if x.get("fx_id") == fx_id or x.get("fn_name") == fn_name and x.get("code_hash") == code_hash), None)
            if existing:
                existing["usage_count"] = int(existing.get("usage_count", 1)) + 1
                existing["keywords"] = list(dict.fromkeys(list(existing.get("keywords", [])) + kws))[:40]
                _index_keywords(vault, existing["keywords"], existing["fx_id"])
            else:
                record = {
                    "fx_id": fx_id,
                    "fn_name": fn_name,
                    "code_hash": code_hash,
                    "sentiment": entry_sent,
                    "purpose": str(ent.get("purpose") or f"{entry_sent} AE scene renderer ({fn_name})"),
                    "mood_tags": list(ent.get("mood_tags") or [entry_sent]),
                    "scene_cues": list(ent.get("scene_cues") or []),
                    "repo_primitives_used": list(ent.get("repo_primitives_used") or []),
                    "learned_from_song": f"{song_title} - {singer}".strip(" -"),
                    "keywords": kws,
                    "python_code": py_code,
                    "usage_count": 1,
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
                sent_list.append(record)
                _index_keywords(vault, kws, fx_id)
                added += 1

        _save_vault_atomic(vault)
        print(
            f"🧠 [AE Learning Vault] Stored +{added} new Python FX functions under sentiment '{sentiment}' "
            f"(Total Sentiment FX: {vault['stats']['total_sentiment_fx']}, Keywords: {vault['stats']['total_keywords']})"
        )

    if async_push and added > 0:
        threading.Thread(target=_async_sync_vault, args=(f"song-fx:{song_title} [{sentiment}]", added), daemon=True).start()

    return vault["stats"]


def lookup_sentiment_ae_fx(
    sentiment: str,
    query_text: str = "",
    limit: int = 8,
    include_other_sentiments: bool = True,
) -> List[Dict[str, Any]]:
    """
    Retrieves stored Python AE scene functions matching a given sentiment & lyric/visual keywords.
    Used both for direct verified reuse AND as learned few-shot examples when Gemini codes new effects.
    """
    vault = load_vault()
    sfx_map = vault.get("sentiment_fx_library", {})
    if not sfx_map:
        return []

    q_kws = set(_extract_keywords(sentiment.replace("_", " "), query_text))
    scored: List[Tuple[float, Dict[str, Any]]] = []

    for sent_key, entries in sfx_map.items():
        if not include_other_sentiments and sent_key != sentiment:
            continue
        if not isinstance(entries, list):
            continue
        for ent in entries:
            if not isinstance(ent, dict) or not ent.get("python_code"):
                continue
            score = 0.0
            if sent_key == sentiment:
                score += 6.0
            ent_kws = set(ent.get("keywords") or []) | set(ent.get("mood_tags") or []) | set(ent.get("scene_cues") or [])
            overlap = len(q_kws & ent_kws)
            score += overlap * 1.5
            score += min(2.0, int(ent.get("usage_count", 1)) * 0.25)
            if score > 0 or include_other_sentiments:
                scored.append((score, ent))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [pair[1] for pair in scored[:limit]]


# ---------------------------------------------------------------------------
# DHRUV RATHEE + PROFESSOR OF HOW: BLENDER-GRADE DOCUMENTARY PLAYBOOK & RULES
# ---------------------------------------------------------------------------

BLENDER_DOC_PLAYBOOK: Dict[str, Any] = {
    "version": "4.0-deep-clusters",
    "sources": [
        "Professor Of How (8 videos / 6,835 cues: Street-Dogs, Nuclear Winter, 26/11 Taj, Starlink vs Jio, Saddam Hussein, 1971 War, Kakori Heist, Sivakasi Firecrackers)",
        "Dhruv Rathee 3D (-e72F_bBcqA Uttarkashi Tunnel 41 Workers, yLvj0KEDsDc Overpopulation)",
        "Fern Pure 3D Cinema (03PJMQ5b2PE Pink Panther Jewel Thieves, 2.12s mystery pacing)",
        "Animagraffs Blender Engineering (PRWwXeRIvoI Nuclear Power Plant, continuous cutaway)",
        "Jared Owen Blender Cutaways (0AqxJn_iLxs Orion Spacecraft, VRpHuznm0j0 Spacesuit)",
        "Zack D Films (uHjkkrlJHXM Wall Street, 0cKZiJCtCzA Spider-Man Tray Physics)",
    ],
    "studied_director_clusters_file": "study_vault/clusters/blender_director_clusters.json",
    "pause_and_hold_rules": {
        "cold_open_quote_drop_s": [1.8, 2.8],
        "chapter_root_pivot_s": [2.1, 2.4],
        "twist_reveal_micro_pause_s": [1.6, 2.0],
        "aftermath_devastation_linger_s": [2.6, 5.8],
    },
    "camera_physics": {
        "depth_planes": {"far_bg": 0.28, "mid_volumetric": 0.58, "near_hero": 1.0},
        "easing": "ease_in_out_quint (16*x^5) + micro_breathing_sin + spring_overshoot",
        "dof_rack_focus": "GaussianBlur(far_bg=10..15px) -> sharp near_hero, subtle focus pull on entrance",
        "card_25d_tilt": "Gentle perspective tilt (-3.5..+3.5 deg) + soft cast drop shadow + directional rim glow",
    },
    "mood_rules": {
        "crisis_danger_alarm": {
            "cues": ["crisis", "collapse", "overpopulation", "danger", "disaster", "death", "warning", "threat", "scam", "fatal", "trap", "खतरा", "संकट", "आबादी", "तबाही", "हादसा"],
            "archetype_3d": "crisis_pillars_donut",
            "palette": "crimson_studio",
            "accent_rgb": [255, 78, 68],
            "bg_style": "blender_city_fog",
            "filter": "blender_crimson_noir",
            "camera_motion": "bezier_dolly_push",
            "transition_out": "light_leak_anamorphic",
            "dof_bg_blur": 14,
            "rim_light": [255, 78, 68],
            "sfx": "thud",
            "lighting_notes": "Deep blood-crimson radial spotlight behind hero + dark silhouette skyline DOF blur + warm rim highlight + anamorphic red light-leak cut.",
        },
        "archival_history_dossier": {
            "cues": ["history", "1947", "1971", "report", "newspaper", "treaty", "proof", "secret", "archive", "letter", "decade", "ancient", "इतिहास", "दस्तावेज", "सबूत", "रिपोर्ट", "अखबार"],
            "archetype_3d": "dossier_3d_highlighter",
            "palette": "archival_charcoal",
            "accent_rgb": [248, 205, 118],
            "bg_style": "parchment_dossier",
            "filter": "warm_archival_dof",
            "camera_motion": "tilt_pan_3d",
            "transition_out": "radial_paper_wipe",
            "dof_bg_blur": 10,
            "rim_light": [248, 205, 118],
            "sfx": "paper_rustle",
            "lighting_notes": "Warm parchment paper plane tilted in 3D space with top/bottom shallow DOF blur + smooth yellow/red highlighter sweep + radial paper wipe.",
        },
        "geopolitics_map_war": {
            "cues": ["war", "army", "border", "map", "india", "pakistan", "china", "territory", "military", "nation", "country", "state", "नक्शा", "युद्ध", "सेना", "सीमा", "भारत"],
            "archetype_3d": "map_3d_tactical",
            "palette": "tactical_slate",
            "accent_rgb": [255, 175, 58],
            "bg_style": "tactical_map_stage",
            "filter": "tactical_teal_amber",
            "camera_motion": "smooth_ortho_drift",
            "transition_out": "motion_blur_whip",
            "dof_bg_blur": 8,
            "rim_light": [255, 175, 58],
            "sfx": "whoosh",
            "lighting_notes": "Dark satellite contour/grid terrain + glowing amber tactical trajectory & location rings + olive-slate shadows + directional motion-blur whip cut.",
        },
        "futuristic_tech_ai_data": {
            "cues": ["ai", "future", "code", "algorithm", "robot", "tech", "data", "percent", "billion", "growth", "economy", "bill", "rupee", "crore", "तकनीक", "भविष्य", "डेटा", "प्रतिशत"],
            "archetype_3d": "ai_3d_neural_sphere",
            "palette": "cyber_indigo",
            "accent_rgb": [90, 215, 255],
            "bg_style": "blender_cyber_stage",
            "filter": "magenta_tech_depth",
            "camera_motion": "orbital_3d_drift",
            "transition_out": "light_leak_cyan",
            "dof_bg_blur": 13,
            "rim_light": [145, 118, 255],
            "sfx": "riser",
            "lighting_notes": "Deep purple-indigo studio fog + faint clockwork/grid rings + glowing glassmorphic stat badges + drifting ambient bokeh + cyan optical flare transition.",
        },
        "emotional_human_tragedy": {
            "cues": ["people", "human", "farmer", "worker", "family", "poor", "struggle", "rescue", "hope", "sacrifice", "tears", "लोग", "मजदूर", "किसान", "परिवार", "संघर्ष", "बचाव"],
            "archetype_3d": "terrain_3d_cutaway",
            "palette": "warm_tungsten",
            "accent_rgb": [255, 185, 72],
            "bg_style": "blender_dusk_spotlight",
            "filter": "warm_epic",
            "camera_motion": "slow_push_rack_focus",
            "transition_out": "cinema_dissolve_bloom",
            "dof_bg_blur": 15,
            "rim_light": [255, 192, 92],
            "sfx": "whoosh",
            "lighting_notes": "Warm golden tungsten key light against deep dusk shadow + slow rack-focus push-in + floating dust motes + warm bloom dissolve.",
        },
        "stat_callout_explainer": {
            "cues": ["why", "how", "reason", "fact", "number", "compare", "ratio", "million", "example", "explain", "क्यों", "कैसे", "कारण", "उदाहरण", "तुलना"],
            "archetype_3d": "timeline_3d_track",
            "palette": "teal_obsidian",
            "accent_rgb": [72, 218, 255],
            "bg_style": "blender_studio_teal",
            "filter": "blender_studio_teal",
            "camera_motion": "bezier_dolly_push",
            "transition_out": "motion_blur_whip",
            "dof_bg_blur": 10,
            "rim_light": [72, 218, 255],
            "sfx": "camera_click",
            "lighting_notes": "Crisp midnight-teal Blender studio stage + directional cyan rim glow behind cutouts + beveled data badges + motion-blur whip transition.",
        },
    },
}


def classify_documentary_mood(text: str, topic: str = "") -> str:
    """Maps a narration line & documentary topic to a calibrated Blender mood preset."""
    txt_low = (text or "").lower()
    top_low = (topic or "").lower()
    # Extra inflected Hindi/English stems so plural/oblique forms match scene mood before topic bias
    extra_cues = {
        "geopolitics_map_war": ["नक्श", "मानचित्र", "युद्ध", "सीमा", "सैनिक", "geo"],
        "archival_history_dossier": ["ऐतिहासिक", "दस्तावेज", "अखबार", "रिपोर्ट", "document", "archive", "treaty", "1947", "1971"],
        "futuristic_tech_ai_data": ["आर्टिफिशियल", "इंटेलिजेंस", "तकनीक", "भविष्य", "टेक्नोलॉजी", "neural", "cyber", "tech"],
        "emotional_human_tragedy": ["किसान", "मजदूर", "संघर्ष", "रोजगार", "गरीब", "tragedy", "worker"],
        "crisis_danger_alarm": ["संकट", "आबादी", "जनसंख्या", "खतर", "तबाही", "crash", "explosion"],
    }
    best_mood = "stat_callout_explainer"
    best_score = 0
    for mood_key, rule in BLENDER_DOC_PLAYBOOK["mood_rules"].items():
        cues = list(rule.get("cues", [])) + extra_cues.get(mood_key, [])
        txt_hits = sum(1 for cue in cues if cue in txt_low)
        top_hits = sum(1 for cue in cues if cue in top_low)
        score = txt_hits * 3 + top_hits
        if score > best_score:
            best_score = score
            best_mood = mood_key
    return best_mood


def lookup_documentary_playbook_rules(text: str, topic: str = "") -> Dict[str, Any]:
    """Returns exact Blender lighting, filter, DOF, rim-light, camera & transition rules for a scene."""
    vault = load_vault()
    playbook = vault.get("blender_doc_playbook") or BLENDER_DOC_PLAYBOOK
    mood = classify_documentary_mood(text, topic)
    rules = dict((playbook.get("mood_rules") or BLENDER_DOC_PLAYBOOK["mood_rules"]).get(mood, {}))
    rules["mood"] = mood
    return rules


def seed_blender_documentary_vault(async_push: bool = False) -> Dict[str, Any]:
    """
    Persists Dhruv Rathee & Professor Of How Blender-grade 3D rules and reusable
    compositor recipes into ae_code_library.json (with GitHub sync).
    """
    with _VAULT_LOCK:
        vault = load_vault()
        vault["blender_doc_playbook"] = BLENDER_DOC_PLAYBOOK
        _save_vault_atomic(vault)

    # Seed reusable Python FX compositor recipes mapped to every documentary mood
    blender_recipes = [
        {
            "fn_name": "bl_3d_parallax_stage",
            "sentiment": "crisis_danger_alarm",
            "purpose": "Dhruv Rathee 3-plane 3D parallax stage (DOF blurred skyline/fog + volumetric radial spotlight + rim-lit cutout)",
            "mood_tags": ["crisis", "overpopulation", "alarm", "blender_3d", "dhruv_rathee"],
            "scene_cues": ["dark_crimson", "city_silhouette", "dof_blur", "anamorphic_light_leak"],
            "keywords": ["blender", "parallax", "dof", "crimson", "silhouette", "spotlight", "light_leak"],
            "repo_primitives_used": ["create_bg_canvas", "apply_color_filter", "draw_giant_bg_text"],
            "python_code": '''def bl_3d_parallax_stage(base_bg_pil, fg_cutout_rgba, t_norm, rim_rgb=(255, 78, 68), blur_px=13):
    from PIL import ImageFilter, ImageEnhance
    import math
    w, h = base_bg_pil.size
    e = 16.0 * (t_norm ** 5) if t_norm < 0.5 else 1.0 - ((-2.0 * t_norm + 2.0) ** 5) / 2.0
    bg_blur = base_bg_pil.filter(ImageFilter.GaussianBlur(max(2, int(blur_px * (1.0 - 0.15 * e)))))
    z0_scale = 1.0 + 0.06 * e
    bw, bh = int(w * z0_scale), int(h * z0_scale)
    frame = bg_blur.resize((bw, bh)).crop(((bw - w) // 2, (bh - h) // 2, (bw - w) // 2 + w, (bh - h) // 2 + h)).convert("RGBA")
    if fg_cutout_rgba is not None:
        glow = Image.new("RGBA", fg_cutout_rgba.size, (*rim_rgb, 0))
        glow.putalpha(fg_cutout_rgba.split()[3].point(lambda a: int(a * 0.55)))
        glow = glow.filter(ImageFilter.GaussianBlur(12))
        cx, cy = w // 2, int(h * 0.52 + math.sin(e * 6.28) * h * 0.008)
        frame.alpha_composite(glow, (cx - glow.width // 2, cy - glow.height // 2))
        frame.alpha_composite(fg_cutout_rgba, (cx - fg_cutout_rgba.width // 2, cy - fg_cutout_rgba.height // 2))
    return frame''',
        },
        {
            "fn_name": "bl_archival_dossier_dof",
            "sentiment": "archival_history_dossier",
            "purpose": "Dhruv Rathee / Prof Of How shallow-DOF tilted newspaper & document flyover with yellow marker sweep",
            "mood_tags": ["history", "dossier", "newspaper", "document", "proof", "archival"],
            "scene_cues": ["parchment_dossier", "warm_archival_dof", "radial_paper_wipe"],
            "keywords": ["newspaper", "dossier", "highlight", "parchment", "archival", "dof", "1947", "1971"],
            "repo_primitives_used": ["draw_highlighter_headline", "draw_year_badge", "frame_photo_card"],
            "python_code": '''def bl_archival_dossier_dof(doc_pil, t_norm, size=(1280, 720)):
    from PIL import Image, ImageFilter, ImageDraw
    w, h = size
    e = 1.0 - (1.0 - max(0.0, min(1.0, t_norm))) ** 3
    sharp = doc_pil.resize((w, h), Image.Resampling.LANCZOS).convert("RGBA")
    soft = sharp.filter(ImageFilter.GaussianBlur(8))
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    cy = int(h * (0.48 - 0.04 * e))
    band = int(h * 0.24)
    md.rectangle((0, cy - band, w, cy + band), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(36))
    return Image.composite(sharp, soft, mask)''',
        },
        {
            "fn_name": "bl_tactical_map_stage",
            "sentiment": "geopolitics_map_war",
            "purpose": "Professor Of How / Dhruv tactical 3D map trajectory arc, radar ping ring, and stealth vignette",
            "mood_tags": ["geopolitics", "map", "war", "border", "trajectory", "radar"],
            "scene_cues": ["tactical_map_stage", "tactical_teal_amber", "motion_blur_whip"],
            "keywords": ["map", "border", "radar", "trajectory", "war", "india", "pakistan", "strategy"],
            "repo_primitives_used": ["draw_callout_pointer", "apply_color_filter"],
            "python_code": '''def bl_tactical_map_stage(canvas_rgba, p0, p1, prog, accent=(255, 175, 58)):
    from PIL import ImageDraw
    import math
    d = ImageDraw.Draw(canvas_rgba, "RGBA")
    ctrl = ((p0[0] + p1[0]) // 2, min(p0[1], p1[1]) - 90)
    steps = max(2, int(36 * max(0.0, min(1.0, prog))))
    pts = []
    for i in range(steps + 1):
        u = i / 36.0
        x = int((1 - u)**2 * p0[0] + 2*(1 - u)*u * ctrl[0] + u**2 * p1[0])
        y = int((1 - u)**2 * p0[1] + 2*(1 - u)*u * ctrl[1] + u**2 * p1[1])
        pts.append((x, y))
    if len(pts) >= 2:
        d.line(pts, fill=(*accent, 235), width=5)
        hx, hy = pts[-1]
        r = int(16 + 10 * abs(math.sin(prog * 9.0)))
        d.ellipse((hx - r, hy - r, hx + r, hy + r), outline=(*accent, 200), width=3)
    return canvas_rgba''',
        },
        {
            "fn_name": "bl_volumetric_cyber_stage",
            "sentiment": "futuristic_tech_ai_data",
            "purpose": "Dhruv Rathee purple-teal holographic clockwork/bokeh background with glassmorphic stat panel",
            "mood_tags": ["ai", "tech", "data", "economy", "cyber", "hologram"],
            "scene_cues": ["blender_cyber_stage", "magenta_tech_depth", "light_leak_cyan"],
            "keywords": ["ai", "data", "stat", "glassmorphic", "bokeh", "hologram", "future", "tech"],
            "repo_primitives_used": ["create_bg_canvas", "draw_year_badge"],
            "python_code": '''def bl_volumetric_cyber_stage(canvas_rgba, t_sec, stat_label="14%", sub_label="GLOBAL SHARE"):
    from PIL import ImageDraw
    import math
    w, h = canvas_rgba.size
    d = ImageDraw.Draw(canvas_rgba, "RGBA")
    cx, cy = int(w * 0.78), int(h * 0.45)
    for k, rad in enumerate((95, 78, 60)):
        ang = t_sec * (0.35 + 0.15 * k) * (1 if k % 2 == 0 else -1)
        x0, y0 = cx + int(math.cos(ang) * 4), cy + int(math.sin(ang) * 4)
        d.arc((x0 - rad, y0 - rad, x0 + rad, y0 + rad), start=int(ang * 57) % 360, end=(int(ang * 57) + 270) % 360, fill=(110, 225, 255, 165), width=6 - k)
    return canvas_rgba''',
        },
        {
            "fn_name": "bl_dusk_rim_spotlight",
            "sentiment": "emotional_human_tragedy",
            "purpose": "Professor Of How warm tungsten key-light + drifting dust particles + rim-lit emotional cutout",
            "mood_tags": ["emotional", "dusk", "spotlight", "dust", "human", "cinema"],
            "scene_cues": ["blender_dusk_spotlight", "warm_epic", "cinema_dissolve_bloom"],
            "keywords": ["spotlight", "dust", "tungsten", "dusk", "emotional", "rack_focus", "bloom"],
            "repo_primitives_used": ["apply_vignette_and_burn", "create_shadow"],
            "python_code": '''def bl_dusk_rim_spotlight(canvas_rgba, t_sec, seed=42):
    from PIL import ImageDraw
    import random, math
    w, h = canvas_rgba.size
    d = ImageDraw.Draw(canvas_rgba, "RGBA")
    rng = random.Random(seed)
    for i in range(18):
        bx = rng.randint(0, w)
        by = rng.randint(0, h)
        px = int((bx + t_sec * rng.uniform(12, 28) * (1 if i % 2 == 0 else -1)) % w)
        py = int((by - t_sec * rng.uniform(10, 24)) % h)
        r = rng.randint(2, 5)
        alpha = int(55 + 45 * math.sin(t_sec * 2.5 + i))
        d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 215, 145, max(15, alpha)))
    return canvas_rgba''',
        },
        {
            "fn_name": "bl_motion_blur_whip_transition",
            "sentiment": "stat_callout_explainer",
            "purpose": "Smooth directional motion-blur whip + anamorphic light-leak cut transition matching Pro Blender edits",
            "mood_tags": ["transition", "whip", "motion_blur", "light_leak", "blender"],
            "scene_cues": ["motion_blur_whip", "light_leak_anamorphic", "radial_paper_wipe"],
            "keywords": ["transition", "whip", "motion_blur", "light_leak", "smooth", "cut", "easing"],
            "repo_primitives_used": ["apply_vignette_and_burn"],
            "python_code": '''def bl_motion_blur_whip_transition(arr_rgb, p_out, mode="light_leak_anamorphic"):
    import numpy as np
    if p_out <= 0.0:
        return arr_rgb
    out = arr_rgb.astype(np.float32)
    h, w, _ = out.shape
    if mode == "motion_blur_whip":
        shift = max(2, int(w * 0.035 * p_out))
        smear = (out + np.roll(out, shift, axis=1) + np.roll(out, -shift, axis=1)) / 3.0
        return np.clip(smear * (1.0 - 0.35 * p_out), 0, 255).astype(np.uint8)
    # anamorphic light leak sweep
    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    flare = np.exp(-((xs - (1.0 - p_out)) ** 2) / 0.045) * p_out * 185.0
    out[:, :, 0] += flare[:, :, None][:, :, 0] * 1.15
    out[:, :, 1] += flare[:, :, None][:, :, 0] * 0.55
    out[:, :, 2] += flare[:, :, None][:, :, 0] * 0.25
    return np.clip(out, 0, 255).astype(np.uint8)''',
        },
    ]

    stats = store_song_ae_fx_code(
        song_title="Blender_Documentary_Playbook",
        singer="DhruvRathee_ProfOfHow",
        sentiment="blender_documentary_3d",
        fx_entries=blender_recipes,
        async_push=async_push,
    )
    return stats


def get_blender_doc_prompt_context(topic: str, scenes_meta: List[Dict[str, Any]]) -> str:
    """
    Builds exact Blender-3D playbook guidance + top learned vault FX snippets
    so Gemini API calls produce spot-on, Dhruv-Rathee/ProfOfHow documentary code.
    """
    lines = ["LEARNED DHRUV RATHEE + PROFESSOR OF HOW BLENDER RULES (USE STRICTLY PER SCENE MOOD):"]
    seen_moods = set()
    for i, sc in enumerate(scenes_meta[:12]):
        txt = sc.get("text", "")
        kw = sc.get("keyword", "")
        r = lookup_documentary_playbook_rules(f"{kw} {txt}", topic=topic)
        mood = r.get("mood", "stat_callout_explainer")
        extra_dir = ""
        try:
            import blender_director_kb
            d_plan = blender_director_kb.direct_scene(f"{kw} {txt}", topic=topic, scene_idx=i, total_scenes=len(scenes_meta))
            p_hold = f", hold={d_plan['pause_hold']['hold_s']}s ({d_plan['pause_hold']['type']})" if d_plan.get("pause_hold") else ""
            extra_dir = (
                f", shot~{d_plan['pacing_and_camera'].get('avg_shot_s', 4.1)}s, "
                f"cutout={d_plan['cutout_style'].get('type')}, cutaway={d_plan['blender_3d_setup'].get('type')}, "
                f"grade={d_plan['color_filter'].get('type')}{p_hold}"
            )
        except Exception:
            pass
        lines.append(
            f"  - Scene {i} [{mood}]: archetype='{r.get('archetype_3d')}', palette='{r.get('palette')}', accent_rgb={r.get('accent_rgb')}, "
            f"filter='{r.get('filter')}', transition_out='{r.get('transition_out')}', sfx='{r.get('sfx')}'{extra_dir}"
        )
        seen_moods.add(mood)

    learned_snippets = []
    for mood in list(seen_moods)[:3]:
        learned_snippets.extend(lookup_sentiment_ae_fx(mood, topic, limit=1, include_other_sentiments=False))
    if learned_snippets:
        lines.append("\nVERIFIED VAULT COMPOSITOR PATTERNS IN RUNTIME:")
        for ent in learned_snippets:
            lines.append(f"  * {ent.get('fn_name')}: {ent.get('purpose')}")

    return "\n".join(lines)

