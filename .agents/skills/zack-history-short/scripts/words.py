"""Word times for the voice (needed for the shot table and captions).
    python words.py voice/vo.wav voice/words.json
Uses faster-whisper on a 16 kHz wav loaded with soundfile (mp3 decoding through av can fail).
Prints the transcript so you can compare it with the script - check no line was dropped."""
import sys, os, json, subprocess, tempfile
import soundfile as sf
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
tmp = os.path.join(tempfile.gettempdir(), "zh_words16.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "16000", tmp], check=True)
audio, _ = sf.read(tmp, dtype="float32")
segs, _ = WhisperModel("base", compute_type="int8").transcribe(audio, language="en", word_timestamps=True)
words = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for s in segs for w in s.words]
json.dump(words, open(out, "w"), indent=0)
print(" ".join(w["w"] for w in words))
print(len(words), "words ->", out)
