"""Expressive Multi-Scene Voiceover Generator for Cartoon Blender New.
Priority:
  1. Gemini 2.5 Flash Preview TTS (when GEMINI_API_KEY has quota)
  2. Free ElevenLabs-Grade Hindi Voice Cloning via AI4Bharat IndicF5 + bundled Charon acting clips
  3. Clean Natural Edge-TTS fallback (no pitch-warping artifacts)
"""
import argparse
import asyncio
import base64
import json
import os
import re
import shutil
import subprocess
import time
import wave
from pathlib import Path
import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent.parent.parent if (BASE_DIR.parent.parent.name == "skills") else BASE_DIR
for f in (REPO_ROOT / "config.env", REPO_ROOT / ".env", Path(".env")):
    if f.exists():
        load_dotenv(f)

KEY = os.getenv("GEMINI_API_KEY")
GEMINI_QUOTA_OK = bool(KEY)
_CAND_REF = [
    REPO_ROOT / ".agents/skills/cartoon-blender-new/resources/ref_voices",
    BASE_DIR.parent / "resources/ref_voices",
    Path("/app/.agents/skills/cartoon-blender-new/resources/ref_voices"),
]
REF_DIR = next((p for p in _CAND_REF if p.exists()), _CAND_REF[0])
REF_CLIPS = {
    "whisper": (REF_DIR / "charon_whisper.wav", "इस गाँव में... सूरज डूबते ही, हर दरवाज़ा जंजीरों से बंद हो जाता था।"),
    "intense": (REF_DIR / "charon_intense.wav", "अचानक आग की रोशनी में उनकी आंखें अंगारों सी चमक उठीं... क्योंकि वे इंसान नहीं थे!"),
    "panic": (REF_DIR / "charon_panic.wav", "पर अम्मा ने मेरे कान में कहा... एक बार भी पलक मत झपकाना!"),
}
_INDICF5_CLIENT = None


def dur_sec(p: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
            text=True,
        ).strip()
    )


def master_studio_mp3(in_wav: Path, out_mp3: Path):
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(in_wav),
            "-af", "highpass=f=70,equalizer=f=125:t=q:w=1.2:g=2.2,acompressor=threshold=-16dB:ratio=2.3:attack=10:release=100,loudnorm=I=-16:TP=-1.5",
            "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3),
        ],
        check=True,
    )


def try_gemini_clip(vo: str, style: str, lang: str, voice_name: str, out_mp3: Path) -> bool:
    global GEMINI_QUOTA_OK
    if not GEMINI_QUOTA_OK:
        return False
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={KEY}"
    payload = {
        "contents": [{"parts": [{"text": f"Speak in {lang} ({style}): {vo}"}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice_name}}},
        },
    }
    try:
        r = requests.post(url, json=payload, timeout=18)
        if r.status_code == 200:
            b64 = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
            raw = base64.b64decode(b64)
            wav_p = out_mp3.with_suffix(".wav")
            with wave.open(str(wav_p), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(24000)
                wf.writeframes(raw)
            master_studio_mp3(wav_p, out_mp3)
            wav_p.unlink(missing_ok=True)
            return True
        if r.status_code == 429:
            print("⚠️ Gemini TTS quota 429 — switching to Free ElevenLabs-Grade IndicF5/Edge TTS.", flush=True)
            GEMINI_QUOTA_OK = False
            return False
        print(f"Gemini TTS HTTP {r.status_code}: {r.text[:140]}", flush=True)
    except Exception as e:
        print(f"Gemini TTS fast-fallback (timeout/net): {e}", flush=True)
        GEMINI_QUOTA_OK = False
    return False


_INDICF5_CLIENT = None
INDICF5_QUOTA_OK = True


def try_indicf5_clip(vo: str, style: str, lang: str, out_mp3: Path) -> bool:
    global _INDICF5_CLIENT, INDICF5_QUOTA_OK
    if not INDICF5_QUOTA_OK or not lang.lower().startswith("hi"):
        return False
    st_low = style.lower()
    if any(w in st_low for w in ("panic", "fast", "urgent", "action", "shock", "terrified")):
        ref_wav, ref_txt = REF_CLIPS["panic"]
    elif any(w in st_low for w in ("intense", "grave", "dark", "dread", "fierce", "ominous")):
        ref_wav, ref_txt = REF_CLIPS["intense"]
    else:
        ref_wav, ref_txt = REF_CLIPS["whisper"]
    if not ref_wav.exists():
        return False
    try:
        from gradio_client import Client, handle_file
        if _INDICF5_CLIENT is None:
            _INDICF5_CLIENT = Client("ai4bharat/IndicF5", verbose=False)
        # Clean ellipses/em-dashes slightly into natural commas for smooth phrasing
        clean_vo = re.sub(r"\s*—\s*", ", ", vo)
        res = _INDICF5_CLIENT.predict(
            text=clean_vo,
            ref_audio=handle_file(str(ref_wav)),
            ref_text=ref_txt,
            api_name="/synthesize_speech",
        )
        raw_wav = out_mp3.with_suffix(".indic.wav")
        shutil.copy(res, raw_wav)
        master_studio_mp3(raw_wav, out_mp3)
        raw_wav.unlink(missing_ok=True)
        return True
    except Exception as e:
        msg = str(e)
        if any(k in msg.lower() for k in ("zerogpu", "quota", "exceeded", "limit")):
            INDICF5_QUOTA_OK = False
        print(f"IndicF5 warn ({out_mp3.name}): {msg[:160]}", flush=True)
        return False


async def _edge_save(text: str, voice: str, rate: str, out_path: str):
    import edge_tts
    for attempt in range(3):
        try:
            kw = {"rate": rate} if (rate and rate != "+0%" and attempt == 0) else {}
            comm = edge_tts.Communicate(text, voice, **kw)
            await comm.save(out_path)
            return
        except Exception:
            if attempt == 2:
                raise
            await asyncio.sleep(1.5)


def clean_edge_clip(vo: str, style: str, lang: str, voice_name: str, out_mp3: Path):
    is_fem = voice_name.lower() in ("kore", "aoede")
    if lang.lower().startswith("en"):
        e_voice = "en-US-AvaMultilingualNeural" if is_fem else "en-US-AndrewMultilingualNeural"
    else:
        e_voice = "hi-IN-SwaraNeural" if is_fem else "hi-IN-MadhurNeural"
    is_fast = any(w in style.lower() for w in ("fast", "action", "panic", "urgent"))
    rate = "+0%" if is_fast else "-4%"

    phrases = [p.strip(" ,") for p in re.split(r"\.\.\.|—", vo) if p.strip(" ,")] or [vo]
    tmp_parts = []
    sil_file = out_mp3.with_name(f"{out_mp3.stem}_sil.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "0.35", str(sil_file)],
        check=True,
    )
    list_file = out_mp3.with_name(f"{out_mp3.stem}_list.txt")
    lines = []
    for i, ph in enumerate(phrases):
        part = out_mp3.with_name(f"{out_mp3.stem}_p{i}.mp3")
        part_wav = out_mp3.with_name(f"{out_mp3.stem}_p{i}.wav")
        asyncio.run(_edge_save(ph, e_voice, rate, str(part)))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(part), "-ar", "24000", "-ac", "1", str(part_wav)], check=True)
        tmp_parts.extend([part, part_wav])
        lines.append(f"file '{part_wav.resolve()}'\n")
        if i < len(phrases) - 1:
            lines.append(f"file '{sil_file.resolve()}'\n")

    list_file.write_text("".join(lines), encoding="utf-8")
    raw_wav = out_mp3.with_suffix(".raw.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(list_file), "-c", "copy", str(raw_wav)], check=True)
    master_studio_mp3(raw_wav, out_mp3)
    for tp in [*tmp_parts, sil_file, list_file, raw_wav]:
        tp.unlink(missing_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", default="voice/story_plan.json")
    ap.add_argument("--voice", default="Charon")
    ap.add_argument("--lang", default="Hindi")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--preserve-cuts", default="", help="Optional existing story_timeline.json whose start/end cuts stay fixed")
    args = ap.parse_args()

    data = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    scenes = data["scenes"] if isinstance(data, dict) else data
    default_voice = (data.get("voice") if isinstance(data, dict) else None) or args.voice
    default_lang = (data.get("lang") if isinstance(data, dict) else None) or args.lang
    prev_tl = json.loads(Path(args.preserve_cuts).read_text(encoding="utf-8")) if args.preserve_cuts else None

    out_dir = Path("voice")
    out_dir.mkdir(parents=True, exist_ok=True)
    cur_t = 0.0
    tl = []

    for idx, sc in enumerate(scenes):
        sid = sc.get("id", idx)
        key = sc.get("key", f"scene_{idx}")
        v_name = sc.get("voice", default_voice)
        lang = sc.get("lang", default_lang)
        style = sc.get("style", "Expressive clear cinematic narration")
        mp3 = (out_dir / f"vo_{sid}_{key}.mp3").resolve()
        engine_used = "cached"
        if args.force or not (mp3.exists() and mp3.stat().st_size > 2000):
            if try_gemini_clip(sc["vo"], style, lang, v_name, mp3):
                engine_used = "gemini-2.5-flash-preview-tts"
            elif try_indicf5_clip(sc["vo"], style, lang, mp3):
                engine_used = "ai4bharat-IndicF5-charon-clone"
            else:
                clean_edge_clip(sc["vo"], style, lang, v_name, mp3)
                engine_used = "edge-tts-clean"

        d = dur_sec(mp3)
        if prev_tl and idx < len(prev_tl):
            st = prev_tl[idx]["start"]
            en = prev_tl[idx]["end"]
            slot = en - st
            # Fit cleanly inside already-rendered scene duration
            if d > slot - 0.6:
                tempo = min(1.28, (d + 0.65) / slot)
                tmp_m = mp3.with_suffix(".fit.mp3")
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-af", f"atempo={tempo:.4f}", "-c:a", "libmp3lame", "-b:a", "192k", str(tmp_m)], check=True)
                tmp_m.replace(mp3)
                d = dur_sec(mp3)
            vo_st = round(st + max(0.25, (slot - d) * 0.45), 3)
        else:
            lead = 0.70 if idx == 0 else 0.45
            tail = 1.40 if idx == len(scenes) - 1 else 0.55
            st = round(cur_t, 3)
            vo_st = round(st + lead, 3)
            en = round(vo_st + d + tail, 3)
            cur_t = en

        tl.append({
            "id": sid,
            "key": key,
            "style": style,
            "engine": engine_used,
            "caption": sc.get("caption", sc["vo"]),
            "vo": sc["vo"],
            "vo_file": str(mp3),
            "vo_dur": round(d, 3),
            "vo_start": vo_st,
            "start": st,
            "end": en,
        })
        print(f"  [{sid}:{key}] {st:.2f}s -> {en:.2f}s (VO@{vo_st:.2f}s, {d:.2f}s, {engine_used})", flush=True)

    (out_dir / "story_timeline.json").write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")
    print("CUT =", [s["start"] for s in tl] + [tl[-1]["end"]])
    print(f"DONE: Total duration = {tl[-1]['end']:.2f}s")


if __name__ == "__main__":
    main()
