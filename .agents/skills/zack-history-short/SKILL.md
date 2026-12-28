---
name: zack-history-short
description: Makes a realistic Zack D Films-style 3D story short (vertical 1080x1920, 15-60 s) end to end WITH CODE (three.js humans, physics, camera, sound), no Blender - asks niche, length and script, offers 5 true ideas, writes the script, makes the voiceover (ElevenLabs if connected, else hands over the script), renders and delivers the MP4. Use when the user says "use the zack history skill", wants a Zack-style 3D short, or "like the Mona Lisa video".
---

# Zack-style 3D story short, made with code

Reference result: **`example4/final_mona_540p.mp4`** ("He stole the Mona Lisa... and fell in love with her", true crime, 36.6 s, Dec 2026) and `example4/contact_sheet.jpg`. Every new video must reach this quality: real-looking MakeHuman people with faces, hair, clothes and expressions, built sets, a moving camera with depth of field, natural hands, cloth physics, music, SFX and narration.

Everything is free: three.js, MakeHuman CC0 assets, public-domain sounds, the user's own voice tool. No AI video, no Blender (the old Blender engine is in `reference/blender_engine.md`, only if the user asks for it).

This file is written for **any agent app** (Claude, Claude Code, Antigravity, Muse, Cursor, ...). Use whatever tools that app has; the names below (AskUserQuestion, web search, ElevenLabs tools) are examples, so use the app's own equivalent.

---

## 0. What the agent needs (check silently first)

- **A shell / code runner** with Python 3.9+, Node 18+, git, ffmpeg, and internet access to npm and GitHub.
- No shell in this app → say in one line that this app can't run the 3D build. You can still do steps 1-3 (questions, ideas, script, voice script) and say the video needs an app that can run code.
- The agent runs every command itself. **Never ask the user to run scripts, install things or open terminals.** If a tool is missing and the agent can install it (pip, npm, winget, brew, apt), install it. If it can't, name the one missing thing in one line.
- Works on Linux, macOS and Windows. On a PC with a graphics card, set `GPU=1` for rendering (much faster). In a cloud box with no GPU, the default software GL is used.

## 1. The 3 questions (always first, one message)

Ask with tappable choices if the app has them (AskUserQuestion or similar). Otherwise ask as a short numbered list. Do nothing else before the answers.
1. **Niche:** Odd history / Science facts / What if / True crime & mysteries (or their own).
2. **Length:** 30 sec (recommended) / 15 sec / 60 sec. Script ≈ 2.7 words per second (15 s ≈ 40 words, 30 s ≈ 80, 60 s ≈ 160).
3. **Script ready?** "No, find ideas" / "Yes, I'll paste it" (then use it word for word).

## 2. Ideas, then the script

- **Search the web** for **5 strange but TRUE stories** in the niche, each told through **one person**. Check every number and quote with a source; cite sources in the message.
- For each idea give the hook line, 1-2 story lines and the ending. Say which one you'd pick and why (one main character, few sets and an emotional ending are easiest and best).
- If the user doesn't pick, or says "just make it", take your pick and say so in one line.
- **Script rules (Zack style):** the first sentence is a hook with a person ("This handyman hid the most famous painting on EARTH... in his bedroom."). Then the fact, the turn, the scale, and back to the person. Short sentences, one CAPS word per sentence for stress, "..." for dramatic pauses. **End on emotion, not a fact.** Never put words in quotes the person didn't say. If a claim is disputed (e.g. a suspect denied it), word it carefully.

## 3. Voiceover (3 cases)

**A. ElevenLabs is connected** (tools like `creative_list_voices` / `creative_generate_speech`):
- List voices (language en, search "deep calm documentary narrator", use case narrative_story) and pick a calm deep narrator, e.g. "Steven - Deep Documentary Narrator". Say which one you picked.
- Generate with model `eleven_v4`, starting the text with `[calm, warm documentary narration, steady pace]`, then the script.
- The result gives **word timings** (`words`, with `start` and `end`). Save them as `voice/words.json` = `[{w,s,e}]`, skipping the bracket tag words. Use the first take unless the user picks another.
- Download the MP3 from its link. If the agent's sandbox can't reach that host, ask the user to download take 1 and drop it into the chat, or (if a device/folder tool exists) let them save it to Downloads and read it from there. Keep building the video meanwhile, because the timings are already known.

**B. ElevenLabs is not connected.** Ask once, with choices:
- "Connect ElevenLabs" → tell them: add the ElevenLabs MCP connector (`https://api.elevenlabs.io/v1/mcp`) in this app's connector/MCP settings, then say "done". Then go to case A.
- "Give me the script" → send the final script **copy-paste ready for ElevenLabs** (the tag line + script, in a code block), plus the voice tips: Steven or Adam style deep narrator, speed ~1.0-1.08, stability ~35-40 %. Ask them to upload the MP3/WAV/M4A when ready. Build the whole video meanwhile with estimated timings (`2.7 words/s`), then re-time it to the real file.
- "I have my own voiceover" → they upload the file.

**C. The user uploaded a voice file.** Convert it if needed (`ffmpeg -i in.m4a voice/vo.mp3`), then get timings:
`python <skill>/code3d/words.py voice/vo.mp3 "<script text>"` → `voice/words.json`. It uses faster-whisper if it can download it, else it aligns the script's phrases to the pauses (tested at ±0.25 s, good enough for cuts).

**Shot cuts come from the word times:** each shot starts on the first word of its beat (e.g. "In 1911" → the theft walk, "Police even came" → the knock). Put them in `CUT=[0, ..., DUR]` in `scene.js`, with DUR = voice length + ~1.4 s.

## 4. Build pipeline (the agent runs all of this)

```
python <skill>/code3d/setup.py <project>       # npm three + puppeteer-core, MakeHuman data, Chrome; ends "RESULT: READY" (~20 s-2 min)
cd <project>
# 1 cast: copy <skill>/example4/cast_mona.py -> cast_<name>.py, edit people, then
python <skill>/code3d/bake.py cast_<name>.py   # -> web/assets/<char>.json/.bin + textures
# 2 scene: copy <skill>/example4/scene_mona.js -> web/scene.js, keep the engine parts, replace SETS + SHOT + CUT
node stills.mjs 1080 <t1,t2,...> s             # full-size stills -> out/s_00.jpg ... LOOK at them
node animatic.mjs 0.25                         # 270x480 motion check -> out/an_*.jpg (make contact sheets; never send as the video)
# 3 final render, two processes on two cores, re-run after any crash (done shots are skipped)
node render.mjs 8201 0,2,4,6,8,10,12  &  node render.mjs 8202 1,3,5,7,9,11
# 4 sound + join
cp <skill>/example4/mix_mona.py mix_<name>.py  # move SFX times to the new cuts
python mix_<name>.py voice/vo.mp3              # -> voice/mix.wav (no voice yet: python mix_<name>.py -> voice/bed.wav)
python <skill>/code3d/assemble.py <name> voice/mix.wav   # -> out/<name>.mp4 + flicker report + out/<name>_sheet.jpg
```

Render time on 2 cloud CPU cores: ~2.5 s per frame, so **~40-70 min for 30-36 s**. On a PC with `GPU=1` it's a few minutes. Tell the user the time once, up front. Long renders: poll in loops of under 10 minutes (`sleep 540; tail render log`) and restart the two `render.mjs` lines if a process died. Background jobs can die when the sandbox restarts, and finished shots are kept.

### scene.js structure (from `example4/scene_mona.js`)
- **helpers**: `box/cyl/plane/lathe`, `spot()` (shadowed spotlight), `pt()`, gold/iron/brass materials, `frameOf()`, `chair()`, `lamp()` with a flickering flame, `trunk()`.
- **SETS**: one `mk('name')` group per place (bedroom, gallery, empty wall, office, cell). Each has `g.L` lights and `g.env` (environment strength). Real-feeling rooms: wallpaper/plaster/parquet/stone textures from `tex.js`, skirting, window with a city backdrop, curtains, shelves with books, small framed paintings, props on tables. 12-20 props per room.
- **CHARACTERS**: `loadChar(name, opts)` from `char.js`. The same baked person can be loaded twice with different clothes (`hero` and `heroS` with the smock). Hats and belts are attached to bones (`c.attach('head', mesh)`).
- **post**: GTAO ambient occlusion, depth-of-field (focus distance + aperture per shot), bloom, ACES tone map, warm/cool grade, vignette, film grain, fade-out.
- **animation helpers**: `stand()`, `sit()`, `walk()`, `head()`, `face()` (expressions + blinks), `view()` camera with focus, `drift()` handheld float.
- **SHOT[i](t)**: one function per shot. It poses everyone for time t and sets the camera. `window.frame(t)` renders exactly one frame, so it's deterministic and can be rendered in any order and in parallel.

## 5. Characters (`bake.py` + `char.js`)

- `bake(name, mac(young, old, muscle, weight), face_targets, proxies, smock=..., skin=...)`. Face targets make every face different: nose hump/scale, chin, head oval/square/round, cheek bones and volume, eye size and bags, double chin. Proxies: eyes HighPolyEyes, Eyelashes01, Teeth_Base, eyebrows, hair (short02/short04), facial hair (Moustache, Full_beard), clothes (male_casualsuit01, male_elegantsuit01), shoes. Skins: young/middleage/old lightskinned male textures (or other skins in the data).
- **Long coat/smock/uniform** = `smock=dict(off, lo, hi, col)`: a garment grown from the body's tights/skirt helper mesh, so it skins and bends with the body. `col` pulls the collar in. Under a smock the shirt part of the suit is hidden and only the trousers stay.
- Expressions use MakeHuman expression units as morphs: smile, worry, stern, sad, shock (mouth-open + brows up), blinks every ~3 s.
- Material rules that fixed real problems: skin with a slight subsurface-like wrap, bump from the skin texture, specular faded at grazing angles (`edge()`), which removes white sparkle dots on hands and face edges. Hair/brows tinted in the shader (`uT`), alpha-tested with alpha-to-coverage. Clothes recoloured with a 2-tone shader (shirt colour above the belt line, trousers below).

## 6. PHYSICS & MOTION RULES (the user's main feedback, never skip)

The user's words: *"hand movement and physics are cooked, fix it"*. A video is not finished until these pass.

**Hands (anatomy, not robot claws)**
- The hand's rest frame is measured from the mesh joints (`hf()`): forward = wrist→middle knuckle, palm normal from index/pinky knuckles.
- `arm(side, target, pole, {F, P})` = 2-bone IK to the wrist, then the hand is turned to a forward direction F and palm direction P. **~62 % of the twist goes to the forearm** (pronation), not all into the wrist.
- `fist(side, k, {f, point, thumb, close})`: each finger bends at all 3 joints (0.72 / 1.0 / 0.62 split), pinky curls more than index (0.78 → 1.2), fingers close together when they curl, and the thumb moves on its own axis. Relaxed hands are k ≈ 0.3-0.45 with a slight breathing change, never 0 (flat) and never a full fist unless gripping.
- Pointing: `point:1` keeps the index straight. Holding a frame: fingers almost straight, thumb out.

**Contact (nothing floats, nothing passes through)**
- Hands that touch something are placed **in world space on the object**: hands on a shoulder (arrest), fingers on the thigh (sitting), fingers interlocked between knees (cell), an arm clamping a painting against the ribs (theft walk). The palm faces the surface.
- Props carried under an arm follow the spine bone each frame (`wp(spine04)` bob) and sit between the arm and the body. Check the zoomed stills for arm-through-board.
- Seated people: hips lowered onto the seat height, thighs forward, feet on the floor. Chair backrest behind the sitter.
- Hats/belts attached to bones, never floating in world space.

**Walking**
- Feet move with planted contact (foot flat during stance, heel-lift and toe-off, swing arc). **Ground speed = stride / cycle time**, so feet never skate: speed 0.92 m/s ↔ cycle 1.2 m.
- **Arms swing like pendulums** opposite to the legs: shoulder swing ±0.36 rad, the elbow bends more on the back-swing, the wrist trails behind (phase lag). An arm holding something keeps its pose (`keep:'L'`).
- Body: hip bob twice per cycle, slight side sway, shoulders counter-rotate against hips.
- Footsteps SFX on every foot contact (every 0.652 s at that walk).

**Cloth physics (real simulation, `cloth` in scene_mona.js)**
- Position-based dynamics: 31x53 particle grid, **240 Hz substeps, 14 constraint iterations**, stretch + shear + bend constraints, damping 0.985, gravity.
- **Inertia from the walk** is fed into the cloth (vertical bob and sideways sway at the step frequency), so the cloth swings with each step.
- Collisions: the board/painting (cloth stays on its front), and a capsule around the arm.
- Pins: the top edge is pinned and the band under the arm is clamped. To reveal the painting the front pins **let go one by one** over ~1.2 s with a small outward push, and gravity pulls the cloth off.
- The sim is deterministic: `cloth.to(t)` re-simulates from the shot start, so any frame can be rendered alone.
- Good next uses of the same solver: capes, curtains in wind, flags, tablecloths, sheets pulled off.

**Camera & time**
- 10-13 long moving takes for 30-40 s. The camera always moves (push-in, reveal, crane, over-shoulder, handheld drift). Focus on the eyes, shallow DOF on close-ups.
- Time-lapse (days passing): at most ~1.2 day-night cycles per second, or it strobes. Cycle the window sun, sky colour, lamp, calendar pages and the person's position.
- X-ray reveal (painting inside a trunk): fade the box materials to ~25 % opacity and turn off their shadows; restore them in every other shot.

## 7. Check before the final render (do all of these, fix, don't just list)

1. **Stills at full size** (`stills.mjs 1080`) at the busiest moment of every shot. **Zoom in** on hands, faces, collars, sleeves, shoes and contact points (crop with ffmpeg). Look for arms through objects, flat or claw hands, floating hands, white specks, holes in clothes, the shirt poking through a coat.
2. **Animatic** (`animatic.mjs`) as contact sheets of every frame: walks don't skate, arms swing, cloth falls naturally, nobody jumps between frames, the camera never goes inside a head or wall.
3. Only then start `render.mjs`. After `assemble.py`, check the flicker report: brightness jumps only at shot cuts (or deliberate time-lapse).

## 8. Sound (`mix_<name>.py`)

- Score synthesised in code (piano arpeggios + pad, minor key turning major at the emotional ending) + room reverb. No downloads, no copyright.
- SFX from `template/sfx/` (public domain) on the action: fire crackle for the lamp, whoosh into the hook, boom on the title cut, footsteps, crowd murmur, door knocks, clock ticks, page turns in the time-lapse, cell door clank, bell at the end.
- **Levels (tested):** voice ~6-9 dB above the bed. Bed = music × 0.29 + SFX × 0.42, ducked 55 % under the voice, high-passed at 70 Hz, loudness −14 LUFS, true peak ≤ −1 dB.

## 9. Deliver

- Send `out/<name>.mp4` (1080x1920, ~30 MB) with one line of context. Also give a copy-paste **title** and **description** (with the real names and the year, and 3-4 hashtags). No captions unless asked.
- If the voice isn't in yet, send the video with music+SFX and say clearly "voiceover not in yet". When the voice arrives, only re-mix and re-join: `mix` + `assemble.py`. **Don't re-render the video.**
- Mention any visible flaw honestly in one line (e.g. hair reads solid in extreme close-ups) and offer the fix.

## Mistakes already made (don't repeat)

| Problem | Fix |
|---|---|
| Stiff, claw or backwards hands | Measured hand frame, forearm twist, per-finger curl (section 6) |
| Arm passed through the carried painting | Board between arm and ribs, arm-capsule collision for the cloth |
| Painting cloth looked like a stiff sheet | Real PBD cloth with gravity, walk inertia, staged pin release |
| Cops' hands hovered above the shoulders | World-space target on the shoulder top, palm down |
| White sparkle dots on hands and face edges | Grazing-angle specular fade (`edge()`) on skin, hair, clothes |
| Shirt showing through the coat / collar gap | Hide the shirt under a smock, pull the collar in (`col`) |
| Shoes poking through the trouser legs | Shoe mesh trimmed below the ankle |
| Time-lapse strobed | ≤ 1.2 day cycles per second |
| The video was sent with no voice | Say it clearly; get the file; re-mix only |
| Sandbox couldn't download the ElevenLabs file | Ask the user to drop take 1 into the chat; keep building with the known timings |
| Whisper model blocked by the network | `words.py` falls back to phrase-to-pause alignment |
| Music as loud as the voice | Bed ×0.29 / ×0.42, ducking, voice 6-9 dB above |

## Files

```
code3d/
  setup.py      project setup (three.js, puppeteer-core, MakeHuman data from GitHub + npm, Chrome) -> RESULT: READY
  bake.py       MakeHuman -> three.js characters (skin weights, face morphs, clothes, hair, smock)
  char.js       character loader + IK arms/legs, hand anatomy, fingers, faces, gaze, attach
  tex.js        procedural textures: wood, parquet, plaster, wallpaper, stone, weave, fabrics, paintings, Paris skyline, calendar
  shoot.mjs     local server + headless Chrome (GPU=1 for a real GPU)
  stills.mjs    full-size stills       animatic.mjs  motion check frames
  render.mjs    resumable per-shot MP4 render     assemble.py  join + sound + QA
  words.py      word timings for an uploaded voice (whisper, or pause alignment)
example4/       Mona Lisa: scene_mona.js (sets, shots, cloth sim), cast_mona.py, mix_mona.py,
                vo_mona.mp3, assets/monalisa.jpg (public domain), final_mona_540p.mp4, contact_sheet.jpg
template/sfx/   public-domain SFX (see SOURCES.txt)
reference/blender_engine.md + scripts/ + example/ example2/ example3/ template/mocap template/tex
                the older Blender engine; use only if the user asks for Blender
```
