# OLD ENGINE: Blender (optional)
Only when the user asks for Blender. The default engine is the code engine in ../SKILL.md. Paths below are relative to the skill folder.


# Zack-style 3D story short — fully in the cloud

Two finished examples (their MP4s were removed to keep the skill under 30 MB; scripts and frames remain):
- **`example2/final_knuckle.mp4`** — "The Man Who Cracked One Hand" (science fact, 61 s, Dec 2026). Made 100 % in the cloud with this exact flow. Its scripts (`example2/*.py`) are the best starting point: seated poses, hand and finger acting, multi-key moving cameras, aging cut, stage walk.
- **`example/final_lost10days.mp4`** — "The 10 Days That Never Happened" (history, 32 s). Older, made on a PC + Modal GPUs.

Everything is free: Blender, MPFB2 humans, CMU mocap, Poly Haven props, public-domain sounds. No AI video.

---

## THE GOLDEN RULE: no PC, no folders, no GPU

The user never sets anything up. **Never** ask them to:
- keep a PC on, open a folder, connect a folder, install Blender/Python, or run a .bat or a script
- render on their GPU, log in to Modal, or paste an API key

Claude does everything in its **own cloud workspace** (Linux, 2 CPU cores, no GPU) and sends the finished video in the chat. The user's only jobs are: answer the 3 questions, pick an idea, approve the script, and (only if Claude has no voice tool) upload a voiceover.

---

## ANY DEVICE: phone, tablet or PC (same flow everywhere)

The whole pipeline runs in Claude's cloud workspace, so the device the user types on does not matter. Rules that keep it working on a phone:
- **Needs only:** a shell/code tool in the session (Bash). If there is no shell tool, say in one line that this chat can't run the 3D build and the user should start it in a chat with code execution (Claude app or claude.ai with the workspace on) — the same chat works on phone and PC.
- **Never use device tools** for this skill: no device_bash, folder access, computer use, browser on their computer, or desktop app. They don't exist on a phone and the user must not need a PC.
- **Taps, not typing:** ask with AskUserQuestion (big tappable choices) wherever possible: niche, length, script, idea pick (4 ideas max per card; put the 5th in the message), script ok / change.
- **Voice from a phone:** the user can upload an mp3/wav/m4a or a zip straight from the phone (Files / Drive / ElevenLabs download). Accept any of these; convert with ffmpeg. If ElevenLabs tools exist, offer "I'll make the voice" as the first choice so they upload nothing.
- **Long render:** say up front the user can lock the phone or close the app — the work keeps running in the cloud. Send updates with SendUserFile / SendUserMessage set to **proactive** so they reach the phone: part 1 halfway, final at the end.
- **Phone-friendly files:** send `out/<name>_share.mp4` (720x1280, ~20-40 MB) first for watching on the phone, then the full 1080x1920 `out/<name>.mp4` for uploading. Keep previews (contact sheets) as small JPGs.
- Keep messages short and in the user's language; one question at a time.

---

## INSTALL (when someone gives you this skill)

1. If it came as a `.skill` / `.zip`: unpack it into its own empty folder, check `SKILL.md` and `scripts/` are there, then hand it back with `propose_skills` / as a `.skill` file so they can save it. Repack with forward-slash paths (zips made on Windows can have `\` paths that break installs).
2. Tell the user in 1-2 lines what the skill does and that they only need to say **"use the zack skill"** — from phone or PC. Do **not** check or touch their PC.

---

## THE FLOW (every new video)

### STEP 1 — the 3 questions (always first, one message)

Use AskUserQuestion if available. Do nothing else before the answers.
1. **Niche:** odd history / science facts / "what if" / true crime & mysteries / other.
2. **Length:** 15 s / 30 s (recommended) / 60 s / other. Script ≈ 2.7 words per second (30 s ≈ 80 words, 60 s ≈ 160).
3. **Script:** "Yes, I'll paste it" (use word for word; only add CAPS for stress) or **"No, find ideas"**.

### STEP 2 — ideas → pick → script

- **Search the web** for **5 strange but TRUE facts** in the niche, each told through **one ordinary person** (a boy, a doctor, a mom). Fact-check every number with at least one source. Give each idea 2-3 lines and say which one you'd pick and why (e.g. "one character at 3 ages = perfect for MPFB's age slider").
- User picks one → write the script (rules in section 1), show it with a short fact-check list, wait for "ok".

### STEP 3 — voiceover

- **If ElevenLabs tools are in the session:** generate it yourself. `creative_list_voices` (languages en, search "calm deep documentary narrator", use_cases narrative_story) → pick a calm narrator (e.g. "Steven - Deep Documentary Narrator") → `creative_generate_speech` with model `eleven_v4`, the script, and a first line `[calm, warm documentary narration, slow measured pace]`. Then `creative_get_generations` gives `full_res_url` → download with curl. The user may also download takes and upload a zip — use whichever they send.
- **No ElevenLabs:** ask the user to upload their voiceover (mp3/wav). Fallback: `tts_gemini.py` (voice Fenrir) only if a key is already set.
- Then: `ffmpeg -i vo.mp3 -ar 48000 -ac 2 voice/vo.wav`, word times with faster-whisper (`words.py`), and **whisper-check** every take against the script. If there are 2 takes, use the one with cleaner pauses and no dropped words.

### STEP 4 — cloud setup (silent, ~5 min, start it while writing the script)

```
bash <skill>/scripts/cloud_setup.sh ~/<project>        # Blender 5.3 Linux, MPFB, asset packs, pip, project folder, check
```
Must end with `RESULT: READY`. Blender lives at `~/tools/blender/blender` (export `BLENDER=` that path). Everything after this runs inside `~/<project>`.

### STEP 5 — build (characters → sets → shots), checking renders as you go

Copy the closest example scripts into the project and edit them (section 8 has the order):
- `example2/chars_knuckle.py` (modern clothes, 6 people, one face at 3 ages) or `scripts/chars1582.py` (period clothes)
- `example2/set_knuckle.py` (kitchen, study, stage) or `scripts/set1582.py` (bedroom, kitchen, square, study)
- `example2/shots_knuckle.py` (`act()` + `path()` — use this one; it is the newer system) 
- `example2/make_props.py`, `scripts/make_sfx.py`, `example2/mix_knuckle.py`

Show the user 1-2 contact sheets on the way (cast faces, set views, mid frame of each shot) — they like to see progress.

### STEP 6 — motion check (no GPU = no workbench/EEVEE)

```
blender -b renders/shots.blend -P preview_cycles.py -- renders/prev 6      # every 6th frame, 180x320, ~2.6 s/frame
python grid.py renders/prev renders/grid_a.jpg 1 900 12                    # look at every frame
```
Fix every bug, rebuild, re-check the frames around the fix. **Never send this preview as "the video"** — it is 5 fps and blurry; a user once thought the real render would lag because of it. If you show it, say clearly "rough animatic, 5 fps, not the final".

### STEP 6b — PHYSICS GATE (mandatory, before any final render)

Nothing may pass through anything: no chair through a body, no arm through a table, no feet in a table base.
```
blender -b renders/shots_<name>.blend -P physics_check.py -- 6          # every 6th frame, ~30 s
```
- Last line must be **PHYSICS_OK**. Each `HIT` line names the character, the prop, the frames and the body part.
- Fix with the solvers in section 4b, rebuild, run the check again. Never start STEP 7 on PHYSICS_FAIL.
- Props held on purpose are named `Hand*` (apple in the palm) and are skipped.

### STEP 7 — final render in the cloud

Tell the user once, up front: **"the final render runs here and takes about 4-5 h for 30 s, 8-10 h for 60 s; I'll send part 1 halfway."** Then:
```
pack: blender -b renders/shots_<name>.blend -P pack.py -- ~/<project>/renders/shots.blend   (must print UNPACKED [])
bash keep_render.sh renders/shots.blend renders/full     # starts render_cloud.py: 432x768, 12 spp adaptive, OIDN, persistent data
```
- **Keep the turn alive:** poll with `sleep 570; bash keep_render.sh ...` (tool calls max 10 min). The workspace restarts every ~40-90 min and **kills background jobs** — `keep_render.sh` restarts the render and drops a half-written frame; frames already done are skipped. Never end the reply while it renders (background jobs die a few minutes after a reply).
- Halfway: encode the finished frames + `voice/mix.wav` at 720x1280 and send **"part 1"** (proactive) so the user sees real quality, even on a phone.
- If the user explicitly offers a faster GPU (their own PC or Modal), see "Optional: GPU render" at the end — never suggest it first.

### STEP 8 — sound, finalize, deliver

```
python mix_<name>.py                      # voice + SFX, ducking, -14 LUFS -> voice/mix.wav
python finalize.py renders/full <name>    # lanczos 1080x1920 + sharpen + look + audio, NO captions -> out/<name>.mp4 + out/<name>_share.mp4
```
- **No captions by default** (user's rule). Add `--captions` only if asked.
- Checks: every frame exists, flicker scan, a still strip from 6-8 moments, whisper the final file.
- Send `out/<name>_share.mp4` (phone-friendly) and `out/<name>.mp4` (full quality) with SendUserFile, status proactive (one line of context). Mention any visible flaw honestly and offer the fix with its time cost.

---

## 1. Script rules (what makes it Zack-style)

- **First sentence = hook with a person:** "This boy heard the same warning a THOUSAND times."
- Then the fact → the cause → the scale → back to the one person.
- Short sentences, one CAPS word per line for voice stress.
- **End on emotion, not a fact** ("Mom… was WRONG.").
- **Fact-check every number** (search). Never put an unverified quote in quotes. If the visuals simplify a fact (e.g. showing the boy start an experiment that really began in his twenties), tell the user in one line.

## 2. Voice

See STEP 3. Word times format: `voice/words.json` = `[{w, s, e}]`. faster-whisper needs a 16 kHz wav loaded with soundfile (mp3 → `av` error). Build the shot table from the word times: each beat starts on its first word. `wt(word, after)` in `shots_knuckle.py` finds a word's time.

## 3. Characters (MPFB2)

### 3a. Free tools (installed by `cloud_setup.sh`)

| What | Where | Licence |
|---|---|---|
| **MPFB2** | `blender --online-mode --command extension install --sync --enable mpfb` | GPL tool, CC0 output |
| **MakeHuman system assets** | http://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip | CC0 |
| **Face units** (ARKit keys) | https://files.makehumancommunity.org/functional/faceunits01.zip | CC0 |

### 3b. A new cast every video (`make()` in chars scripts)

```python
CAST["boy"] = make("Boy",
  {"gender":1.0, "age":0.17, "muscle":0.45, "weight":0.55, "height":0.45, "proportions":0.5,
   "race":{"caucasian":0.95,"asian":0.0,"african":0.05}},
  DON + [T("r-eye-scale-incr",0.55), T("l-eye-scale-incr",0.55)],   # face targets
  "short02", "eyebrow002", ["male_casualsuit02","shoes05"],
  "young_caucasian_male", (1.0,0.86,0.76), 0.6, eye_tex="eye_boy.png", hair_col=(0.33,0.21,0.13))
```
- **Age:** 0.17 ≈ 9 yrs, 0.5 ≈ 25, 0.56-0.58 ≈ 35, 0.9 ≈ 68, 1.0 ≈ 80+.
- **Same person at several ages:** one shared list of face targets (`DON = [...]` in `chars_knuckle.py`) + different age, hair and `head-age-incr/decr`. Cut between ages on a time word ("FIFTY years") with a light change.
- Make each face clearly different: head-round/oval, eye size, cheeks, nose hump/point, chin, ears, eye bags.
- Realism already in the scripts, don't remove: `new_skin()` (flush masks, pores, roughness 0.45-0.62, thin SSS), wrinkle nodes, `big_iris.py`, `slider_max = 2`, AgX Punchy.
- **Hair:** strand hair (`hair.py`) for anyone close to camera. MPFB mesh hair (`ponytail01`, `bob02`) is fine for mid/background people and when strands come out messy (the mom's swept-back strands stuck out sideways → ponytail mesh fixed it).
- **Modern clothes:** MPFB `male_casualsuit02`, `male_elegantsuit01`, `female_elegantsuit01` + `costume.split_retex()` fabrics; `costume.bell()` skirt and `arc_panel()` apron for 1930s dresses. Avoid `drape()` vests on kids (looked like a sandwich board).
- Check: `blender -b --factory-startup -P chars_x.py -- renders/cast 24 400 boy_happy,mom_angry,... renders/cast_x.blend` → `sheet.py`.

### 3c. Expressions

`EXPR` dicts of ARKit keys (up to 2.0): neutral, focus, happy, smile, shock, guilty, confused, angry, scold, determined, excited, teary (+ sad, crying, yawn in 1582). Face + head pose together, asymmetry, ease 6-10 frames, blink every 2.4-4 s. Talking/scolding characters: drive `jawOpen` from voice loudness. Catch-light near the lens on every face shot.
- **Tears at the cloud resolution (432 px) read as dark lines** — at low res skip tears or make them radius ≤ 0.0008 and only on a big close-up; prefer "teary" expression alone.

## 4. Movement

- **Mocap** (CMU, in `mocap/`): walk 08_01, brisk_walk, slow_walk (3.75 s), sad_walk, run, jog, excited_walk, wave_point, sit_stand, yawn_stretch, crying, sad, get_up_back, angry_gestures, jump_forward, get_up_floor. More: `https://raw.githubusercontent.com/meshula/cmu-mocap/master/data/<subject>/<take>.bvh`.
  - `M.apply(arm, clip, frame_start, frames, fps, start=(x,y), heading=(dx,dy), speed, src_from, plant=True)`.
  - **Before `M.apply`: key the rig at (0,0,0) for that frame AND `scene.frame_set(frame_start)`** — otherwise the rig is still at FAR (500,0,0) and the walk lands kilometres away.
  - `clip duration ≥ shot length × speed`, or it loops and jumps back. Slow old-man walk: slow_walk at speed 0.55.
- **Holds (`act()` in `shots_knuckle.py`)** for everything that is not a walk: per-frame head nod/yaw/tilt, breathing, sway, sob, aimed arms, finger shapes. Helpers:
  - `seated=True` + seat height → thighs forward, shins down, rig lowered onto the seat.
  - `hands_front(side)`, `hands_face(side)`, `wag(side, t)` (scolding finger), `weighted(dict, k)` to blend in/out.
  - Finger shapes `FIST`, `OPEN`, `POINT`; `crack_k(t, times)` = quick squeeze for knuckle cracks.
- **Rest keys:** key every bone (rotation AND location) at rest on frame 1 for every rig, and key `root` location at the start/end of each hold — otherwise mocap root offsets leak into other shots.
- Set CONSTANT interpolation on rig, light and world keys (Blender 5 ignores the preference in background mode). F-curves are under layers → strips → channelbags (`M_fcurves()`).

## 4b. Physics (contact solving, `scripts/physics.py`)

The user's rule: **things must never go through a person.** A seated man sits ON the chair, his chest and
arms stay above the table, his feet stay on the floor beside the table base. Done with real triangle-vs-triangle
overlap tests between the posed, clothed character mesh and each prop, so open meshes (chairs, cards, leaves) work.

Use at the end of `shots_<name>.py`, after all `act()`/`move()` calls (see `example3/shots_marathon.py`):
```python
sys.path.insert(0, HERE); import physics as PH
fr = list(range(a, b + 1))                                     # the shot's frames
TB = [PH.obj_bvh(obj(n)) for n in ("PTableTop", "PTableFelt", "PTableLeg", "PTableFoot")]
PH.sit(RIG["felix"], obj("PChair0"), [a], fr, fwd=(0, 1, 0), table=TB)   # chair under hips, body resting on the seat,
                                                                          # backrest clear, body+chair back from the table
PH.lift_arms(RIG["felix"], fr, [(n, PH.obj_bvh(obj(n))) for n in props_on_table])  # raise elbows/hands out of tops, coins, cards
print(PH.report(RIG["felix"], fr[::3], ...))                   # must be []
```
- `PH.hold_all_bones(rig, f)` / `act()` keys **every bone** at the start and end of each hold. Without it,
  the next shot's mocap hip rotation blended back across the hold and Félix's legs slowly swung 90° through his chair.
- **Chairs face away from the table**: the backrest goes behind the sitter (Poly Haven `painted_wooden_chair_01`
  has its back toward +y at rz=0, so a sitter facing +y needs rz=180).
- Seat height is measured, not guessed: `sit()` raises the body in 5 mm steps until the seat stops cutting the hips.
- Leave room: sitters start ≥ 0.18 m behind the table edge; table bases (pedestal feet) radius ≤ 0.17 m.
- Hands resting on a table: the arm solver lifts the elbow (upper arm) and the hand (forearm) separately,
  3° at a time, plus one extra step so there is a hair of air above the surface.
- Running through a finish line: hide the tape if the story says someone broke it earlier; never let a body
  pass through it.
- The checker maps hits to bones through vertex weights (exact), not distance to bone (gave "breast" for elbows).

## 5. Sets

- Poly Haven props/textures (`fetch_polyhaven.py`), rooms in code (`room()`, `box()`, `cyl()`, `quad()`, `picture()`, `curtain()`, `shelf()`, `books()`, `wall_clock()`, `frame_pic()` in `set_knuckle.py`).
- 12-20 story props per room; story props drawn in PIL (`make_props.py`: diploma, journal cover, photo; `make_calendar.py`).
- **WoodenTable_03 is a drawer chest**, not a table — fine as a desk, build kitchen tables in code.
- Each set far apart (kitchen x=0, study x=12, stage x=30); unused people keyed to FAR.
- Interiors open to the sky leak light: close a stage/hall with dark walls on every side incl. behind the curtain.

## 6. Lighting and colour

One motivated key per set + soft fill (window/sun by day, pendant lamp at night, spotlight on stage), warm/cool split, face brightest, complementary colour behind the character, catch-light, AgX Punchy. Time passing = key the window light colour/energy at each time word ("TEN years… THIRTY… FIFTY").

## 7. Camera — few cuts, the camera always moves

- 6-9 long takes per 30-60 s; cut only when place/time changes.
- `path(shot, [(t, loc, tgt, lens), ...], fstop)` in `shots_knuckle.py`: eased multi-key moves (push-in, pull-out reveal, over-shoulder, crane-up, follow). **Keys must be in time order.**
- Focus on the eyes: default focus = target moved 8 cm toward the lens; f/2.4-4.
- Check no key puts the lens inside a head or a wall (an over-shoulder end key went through the doctor's head).
- Vertical 1080x1920, faces in the upper-middle third.

## 8. Build order (inside the project)

1. Script + fact-check + approval → 2. voice + words.json + whisper-check →
3. **shot table** from word times (name, start, set, characters, action, camera, expression) →
4. `chars_<name>.py` → cast sheet → 5. `set_<name>.py` on the cast blend → set views →
6. `shots_<name>.py` (mid / ends / chosen frames) → fix → 7. `preview_cycles.py` every 6th frame → grids → fix →
7b. `physics_check.py` → PHYSICS_OK →
8. `make_sfx.py`, `mix_<name>.py` → 9. pack → `keep_render.sh` loop → part 1 → 10. `finalize.py` → checks → deliver.

## Checks (do all, fix, never just list)

- Every frame exists; flicker scan (mean-brightness jump > 6 not at a cut or real motion = bug).
- Contact sheets of every 6th preview frame — look at every one.
- Zoom: eyes, mouth, hands (no passing through body), clothes edges, readable props.
- `physics_check.py` prints PHYSICS_OK (no body through any chair, table, prop or wall).
- Whisper the final MP4: no dropped lines, no stage directions read aloud.

## Mistakes we already made (don't repeat)

| Problem | Fix |
|---|---|
| Asked the user to run a .bat / keep PC on / render on GPU | Never — everything renders in the cloud |
| User judged the 5 fps preview as "laggy, not clear" | Call it a rough animatic; send real full-fps part 1 halfway |
| Background render died silently | Workspace restarts kill jobs → `keep_render.sh` on every poll |
| Walk landed far away / camera saw nothing | `frame_set(fs0)` + rig at 0 before `M.apply` |
| Walk jumped back mid-shot | Clip shorter than shot → lower speed / src_from 0 |
| Standing character looked seated | Rest keys for every bone on frame 1 |
| Mocap root offset in other shots | Key root location at each hold's start/end |
| Camera went through a head / wrong move | Time-ordered keys; check over-shoulder positions |
| EEVEE/workbench "Unable to open display / EGL" | No GPU in the cloud → Cycles for previews too |
| Kid sunk below the table | Cushion + higher seat height |
| Messy strand hair on mom | Mesh ponytail for mid shots |
| Tears look like dark lines at 432 px | Skip tears or make them tiny; "teary" face only |
| Captions unwanted | `finalize.py` has no captions unless `--captions` |
| Characters floating / in other sets | CONSTANT interpolation + FAR keys |
| Waxy skin / dead eyes | `new_skin()`, catch-light |
| Magenta video | Blend in gbrp |
| Too many cuts | 6-9 long moving takes |
| Chair/table went through the man (user complaint) | `physics.py` sit + lift_arms, `physics_check.py` gate before render |
| Seated legs swung through the chair over the shot | Key every bone at each hold's start and end (`hold_all_bones`) |
| Chair backrest between the man and the table | Rotate the chair so the backrest is behind the sitter |
| Feet inside the table's pedestal base | Small base (r ≤ 0.17 m), sitters further back |

## Files

```
scripts/
  cloud_setup.sh     Blender 5.3 + MPFB + packs + pip + project + check (run first)
  render_cloud.py    resumable cloud CPU render (432x768, 12 spp, OIDN)
  keep_render.sh     start/restart the render; run on every poll
  preview_cycles.py  motion check without GPU;  grid.py  contact sheets
  finalize.py        frames -> 1080x1920 look + audio (captions optional)
  physics.py         contact solvers: sit(), lift_arms(), hold_all_bones(), report()
  physics_check.py   whole-video collision gate -> PHYSICS_OK / HIT list
  make_sfx.py        synthesised knuckle pops + applause (no downloads)
  chars1582.py  set1582.py  shots1582.py  make_calendar.py   1582 example pipeline
  hair.py costume.py big_iris.py doc_pose.py mocap.py fetch_polyhaven.py mpfb_loadpack.py
  mix.py assemble.py post.py captions.py common.py sheet.py words.py tts_gemini.py pack.py
  new_project.py check_setup.py
  modal_render.py render_frames_gpu.py preview_wb.py   (optional GPU route only)
example3/   Olympic Nap (1904 marathon): seated table scene with physics, road/orchard/stadium sets, shorts cut from trousers, held props
example2/   knuckle short: chars/set/shots/make_props/mix scripts, words.json, shots.json, final_knuckle.mp4
example/    1582 short: final video, vo.txt, words.json, shots.json, frames/
template/   mocap/ (16 CMU clips), sfx/ (public-domain recordings + kit accents), tex/ (eyes, calendars)
```

## Optional: GPU render (only if the user asks for faster)

If the user offers their own NVIDIA PC or a Modal account: pack the blend, then either `modal_render.py` (10 × L40S, ~$6 per 30 s, `modal setup` login done by the user) or a one-click Blender 5.3 Cycles OPTIX script on their PC (1080x1920, 64 spp). Same `finalize.py` afterwards. Never make this the default.
