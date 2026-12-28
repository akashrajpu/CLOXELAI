"""Narration with Gemini TTS (Google AI Studio key, free tier). Fast: ~seconds per line.

  python tts_gemini.py narration.txt voice.mp3 [--voice Charon] [--model gemini-2.5-flash-preview-tts] [--redo 3,5]
narration.txt: one chunk per line, optional delivery note in [brackets] at the start (same format as tts_qwen.py).
Key: GEMINI_API_KEY env var, or read from the user's saved Windows environment (setx) if this process predates it.
Lines are cached in gem_parts/ so --redo only remakes those lines.
"""
import sys, os, re, io, json, base64, argparse, subprocess, time, wave, array, urllib.request, urllib.error

STYLE = "Read this like a warm, friendly, slightly playful storyteller telling a fun riddle to a friend, natural pacing with little dramatic pauses"
ap = argparse.ArgumentParser()
ap.add_argument("script"); ap.add_argument("out"); ap.add_argument("--voice", default="Charon")
ap.add_argument("--model", default="gemini-2.5-flash-preview-tts"); ap.add_argument("--redo", default="")
ap.add_argument("--whole", action="store_true", help="one request for the whole script (free tier allows ~10 requests/day per model)")
ap.add_argument("--style", default="", help="short delivery direction prefixed in --whole mode, e.g. \"Say like a hyped live battle reporter\" (transcribe after: it can get read aloud)")
a = ap.parse_args()

def key():
    k = os.environ.get("GEMINI_API_KEY")
    if not k and os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as r: k = winreg.QueryValueEx(r, "GEMINI_API_KEY")[0]
        except OSError: pass
    if not k: raise SystemExit("GEMINI_API_KEY not set")
    return k
KEY = key()

def reply_pcm(r):
    """All audio parts of a reply as 24 kHz mono 16-bit PCM (the 3.8 models send a WAV file inside the part)."""
    out = b""
    for part in ((r.get("candidates") or [{}])[0].get("content") or {}).get("parts", []):
        inl = part.get("inlineData") or {}
        if inl.get("data"):
            raw = base64.b64decode(inl["data"])
            if raw[:4] == b"RIFF":
                with wave.open(io.BytesIO(raw), "rb") as w: raw = w.readframes(w.getnframes())
            out += raw
    return out

def pcm_ok(pcm, min_sec=0.2):
    """True only if the audio is long enough and not silent. An empty or silent reply used to be saved as silence (the Burglar clips vo_b..vo_g)."""
    if len(pcm) < int(24000 * 2 * min_sec): return False
    s = array.array("h"); s.frombytes(pcm[: len(pcm) // 2 * 2])
    return max(abs(x) for x in s) > 300

def tts(text, style, prompt=None):
    prompt = prompt or f"{STYLE}{', ' + style if style else ''}:\n{text}"
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": a.voice}}}}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{a.model}:generateContent"
    for attempt in range(5):
        req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": KEY})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=120))
            pcm = reply_pcm(r)
            if pcm_ok(pcm): return pcm
            print("  empty or silent reply (finish:", (r.get("candidates") or [{}])[0].get("finishReason"), ") - retrying", flush=True); time.sleep(3); continue
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="ignore")[:300]
            if e.code in (429, 500, 503) and attempt < 4: print("  retry", e.code, flush=True); time.sleep(20 * (attempt + 1)); continue
            raise SystemExit(f"HTTP {e.code}: {msg}")
    raise SystemExit("no audio after retries: " + text)

items = []
for l in open(a.script, encoding="utf-8-sig").read().splitlines():
    l = l.strip()
    if not l: continue
    m = re.match(r"\[([^\]]+)\]\s*(.*)", l)
    items.append((m.group(1), m.group(2)) if m else ("", l))
base = os.path.dirname(os.path.abspath(a.out)); d = os.path.join(base, "gem_parts"); os.makedirs(d, exist_ok=True)
with open(os.path.join(base, "clean_script.txt"), "w", encoding="utf-8") as f: f.write(" ".join(t for _, t in items))
if a.whole:
    # the TTS model reads ANY instruction text aloud, so send only the words to be spoken
    script = "\n".join(t for _, t in items); prompt = f"{a.style}:\n{script}" if a.style else script
    pcm = tts(script, "", prompt); SR = 24000
    tmp = os.path.join(d, "whole.wav")
    with wave.open(tmp, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", "silenceremove=start_periods=1:start_threshold=-50dB,loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-b:a", "192k", a.out], check=True)
    print("done ->", a.out); sys.exit()
redo = {int(x) for x in a.redo.split(",") if x.strip()}
pcm = b""; SR = 24000
for i, (style, txt) in enumerate(items):
    p = os.path.join(d, f"{i:03d}.pcm")
    if not (os.path.exists(p) and pcm_ok(open(p, "rb").read())) or (i + 1) in redo:
        open(p, "wb").write(tts(txt, style))  # a cached part that is silent or empty is remade
    pcm += open(p, "rb").read() + b"\0\0" * int(SR * (.45 if txt.endswith(("?", "...", "…")) else .28))
    print(f"  {i + 1}/{len(items)} {txt[:60]}", flush=True)
tmp = os.path.join(d, "all.wav")
with wave.open(tmp, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", "silenceremove=start_periods=1:start_threshold=-50dB,loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-b:a", "192k", a.out], check=True)
print("done ->", a.out)
