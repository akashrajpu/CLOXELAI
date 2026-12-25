---
name: cartoon-blender-new
description: >-
  Creates realistic Claude / Blender-grade 3D cartoon and horror story videos on any topic
  (horror, folk tales, kids moral, thriller, mystery, comedy, documentary) in 16:9 (1280x720)
  or 9:16 (1080x1920) using Three.js, rigged MakeHuman CC0 humans, GTAO/DOF/ACES lighting,
  Gemini 2.5 neural voice acting, mood-synced audio mixing, and Chrome Devanagari/English
  subtitle overlays. Use when the user asks to use "cartoon blender new", "new cartoon skill",
  wants a 3D cartoon/horror story video like Amavas Ki Chaukhat on any new topic, or wants to
  make realistic 3D animated stories without primitive flat shapes.
---

# Cartoon Blender New — Universal 3D Story Studio

Reference gold standard: `/Users/mrakash/Desktop/CATELL/amavas_ki_chaukhat_claude_3d.mp4` and its scene code in `/Users/mrakash/Desktop/CATELL/horror_3d_studio/web/scene.js`.

Every video built with this skill must deliver:
- **Realistic rigged MakeHuman 3D humans** (faces, brows, eyes, cloth/saree/smock coats, IK hands touching props cleanly, blinks, shock/worry/smile expressions) — never primitive capsule/sphere characters.
- **Built atmospheric 3D sets** (temples, huts, rooms, forests, campfires, glowing embers, lamps/diyas, procedural stone/wood/roti/mud textures) with `GTAO`, shallow `DOF`, restrained `ACES` bloom (never blowing out highlights into bokeh rings), and mood lighting.
- **ElevenLabs-grade expressive narration** via `gemini-2.5-flash-preview-tts` (with per-scene emotion & breathing cues), automatic **free `ai4bharat/IndicF5` zero-shot cloning of bundled `Charon` horror voice clips** when Gemini quota is exhausted, or the user's ElevenLabs MP3 if provided.
- **Razor-sharp Hindi / Hinglish / English overlays** rendered via Chrome CoreText transparent RGBA PNGs (`badge`, gold-rimmed title card, black-outlined bottom captions).

---

## 1. Story & Plan (`voice/story_plan.json`)

Accept **any topic, script, or genre** from the user (horror, kids moral, mystery, historical drama, comedy, adventure). If only a brief topic is given, write 6–10 punchy visual scenes (`30–75s` total) in the user's chosen language (`Hindi`, `Hinglish`, or `English`) and aspect ratio (`16:9` default for story videos, `9:16` for Shorts/Reels).

Create `voice/story_plan.json`:
```json
{
  "voice": "Charon",
  "lang": "Hindi",
  "scenes": [
    {
      "id": 0,
      "key": "opening_hook",
      "style": "Whisper softly with chilling suspense",
      "caption": "Short clean on-screen subtitle line.",
      "vo": "Dramatic spoken line... with natural pauses."
    }
  ]
}
```
Voice presets for `gemini-2.5-flash-preview-tts`: `Charon` (deep/horror/documentary), `Fenrir` (intense/thriller), `Kore` (warm female/mother), `Puck` (lively/kids/comedy), `Aoede` (calm storytelling).

---

## 2. Initialize Project & Expressive Voiceover

Run [init_project.py](./scripts/init_project.py) to set up a clean project folder (symlinking cached `node_modules` and MakeHuman `vendor/` from `horror_3d_studio` in under 1 second):

```bash
python3 /Users/mrakash/Desktop/CATELL/.agents/skills/cartoon-blender-new/scripts/init_project.py /Users/mrakash/Desktop/CATELL/<project_name>
cd /Users/mrakash/Desktop/CATELL/<project_name>
```

Generate studio-equalized expressive voice clips and exact cut timestamps (`voice/story_timeline.json` + `CUT` array):

```bash
python3 tts_director.py --plan voice/story_plan.json --voice Charon --lang Hindi
```

*(Note: If the user provides an ElevenLabs MP3 instead, slice/align it into `voice/story_timeline.json` and skip re-rendering 3D if only audio changed.)*

---

## 3. Cast & 3D World (`cast.py` + `web/scene.js`)

1. **Bake Cast:** Write `cast.py` using MakeHuman macros, distinct face targets, hair/beards, `HighPolyEyes`, `Teeth_Base`, `Sari1`, `male_casualsuit01`, and `smock` coats/kurtas. Verify available skin/proxy names under `vendor/mhdata/package/public/data/`, then run:
   ```bash
   python3 /Users/mrakash/Desktop/CATELL/.agents/skills/zack-history-short/code3d/bake.py cast.py
   ```
2. **Build `web/scene.js`:** Adapt from `/Users/mrakash/Desktop/CATELL/horror_3d_studio/web/scene.js`:
   - Keep `W` and `H` parameterized from `?w=...&h=...` (supports both `1280x720` and `1080x1920`).
   - Put exact `CUT` timestamps printed by `tts_director.py` into `const CUT = [...]`.
   - Build rich multi-prop 3D environments for each beat (`12+` meshes/props per set, procedural `T.stone/wood/plaster/cv` textures).
   - **Anatomy & Physics rules:**
     - Never clip hems/skirts through props or legs: crouch (`hip(-0.74)`), half-rise (`hip(-0.18)`), or move characters back so IK hands land accurately on props (`roti`, door handles, shoulders) within arm reach (`~0.52m`).
     - Use pseudo-random (`sin` hash) surface spots on procedural textures (avoid spiral golden-angle patterns on flat food/props).
     - Anchor tree branches inside pivot groups at the trunk so no branch floats.
     - Keep bright emissive/spotlights balanced (`bloom` threshold `>= 1.35`) so `ShaderPass` bloom never creates ring/petal ghost copies.

---

## 4. Mandatory Stills Check Before Rendering

Render one frame per shot with `GPU=1` (`BypassSandbox: true` for Chrome DevTools socket) and visually inspect the contact sheet (`read_file`) before running the full render:

```bash
GPU=1 node stills.mjs 1280 <t0,t1,t2,...> check 16:9
ffmpeg -v error -y -i out/check_%02d.jpg -vf "scale=640:360,tile=2x4" out/check_grid.jpg
```

Check every shot for dark exposure, camera clipping, hand-to-prop contact, face focus (`foc` distance), and clothing intersections. Fix any issue and re-verify before step 5.

---

## 5. Parallel GPU Render, Sound Mix, Overlays & Final Assembly

1. **Render shots in parallel (`1280x720 @ 24fps` for 16:9, or `1080x1920 @ 24fps` for 9:16) with `GPU=1` (`BypassSandbox: true`):**
   ```bash
   GPU=1 node render.mjs 8201 0,2,4,6 1280 24 16:9
   GPU=1 node render.mjs 8202 1,3,5,7 1280 24 16:9
   ```
2. **Mix mood-matched score, SFX & voiceover (`-14 LUFS`, voice-ducked):**
   ```bash
   python3 mix_audio.py --mood horror --timeline voice/story_timeline.json --out voice/mix.wav
   ```
   *(Available `--mood` values: `horror`, `thriller`, `adventure`, `kids`, `sad`, `documentary`.)*
3. **Render Chrome transparent PNG overlays (`BypassSandbox: true`):**
   ```bash
   node render_overlays.mjs --title "<Story Title>" --sub "<Tagline>" --badge "पूरी कहानी" --title-shot 1 --aspect 16:9 --theme horror
   ```
4. **Composite final MP4 + QA sheet & inspect:**
   ```bash
   python3 compose_video.py /Users/mrakash/Desktop/CATELL/<output_name>.mp4 --audio voice/mix.wav
   ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate -of json /Users/mrakash/Desktop/CATELL/<output_name>.mp4
   ```
   Always view `out/final_sheet.jpg` via `read_file` to confirm subtitles, badge, title card, and picture quality before delivering the final MP4.
