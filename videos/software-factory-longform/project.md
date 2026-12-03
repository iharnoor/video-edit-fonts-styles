# Software Factories, explained (long form, 16:9, 24p, 15:27.96)

Built Nov 29, 2026 from `~/Downloads/soft factory/`: `IMG_0059.MOV` (camera, 1397.6 s, HEVC 1920x1080 24p, −180° rotation tag:
ffmpeg auto-rotates it; FCP honours the tag) and `Screen Recording 2026-11-29 at 10.56.01 PM.mov` (3456x2234, VFR, 1266.6 s, own mic track).
Part of the Software Factories series (shorts parts 1–6: IMG_0027, 0038, 0045, 0046, 0047, 0049/0050). Deliverables: `~/Movies/FCP/software-factory-longform/`.

## Style
Screen Share long form (repo default), built like `free-claude-code-longform` with the rules from PR #28 / #29 / #30 on origin/main 06dc6b4:
no title overlay, the burst plays full frame, corner cam and every overlay on their own lanes, wrong claims become pickups or cuts (≤4 notes, used only for names).
Series look from img0045/img0047 (high contrast): #050505 floor, white Pixelify Sans caps, VT323 numbers, ultraviolet #9B4DFF, hard shadows,
the conveyor strip with one violet crate; Ocular tick/gentle/touch SFX; "Problem Solver" bed (hook + outro only); the series LUT on the camera.
What changed vs the free-claude-code long form: ultraviolet accent and pixel type instead of terracotta/Poppins, ultraviolet corner-cam ring, series conveyor on chapter cards, 24p timeline.

## Sync
Recorded at the same time. 10 ms envelope xcorr, then 5 fine WAV checks: screen audio = camera + 1.4138 s (100 s) … 1.4058 s (1200 s), linear fit;
the screen file's audio starts 0.0338 s after its video → screen video time = camera + 1.4145 − 7.3e−6·t + 0.0338 (`plan.OFF`).
**Gotcha:** an `fps=1/8` filter contact sheet of this VFR file was mislabelled by up to ~60 s; the screen index in `edit/idx/` uses one exact `-ss` seek per frame.

## Pipeline (scripts/, run with ~/.cache/fast-rpn/venv/bin/python)
transcribe.py (AssemblyAI, key never printed) → sync.py / sync_fine.py → cut.py (word-index ranges, 51 pieces) → plan.py (screen rules + HF scenes) →
cornercam.py (52 clips) → gfx.py (10 chapter cards, 4 name tags) → burst.py → stills.py (held frames) → hf/index.html (HyperFrames 0.8.148, `render -f 24`) →
audio.py → make_fcpxml.py → preview.py.

## FCPXML lanes
spine IMG_0059 (dialogue, +5.0 dB) · 1 Screen (live screen punched in with adjust-transform, or held-frame ProRes clips) · 2 Data · 3 Corner Cam · 4 Burst · 5 Names · 6 Chapters · −1 music · −2 effects.
Chapter markers on the spine. All offsets/starts on the 1/24 grid. LUT: `graphics/software-factories-high-contrast.cube` (= img0045-rpn.cube) — apply as Custom LUT on the camera (not in the XML).

## What was cut (camera time)
Count-ins (0–5.4), "like when you write ship code" restart, **"open sourced Adobe Photoshop, Premiere, 17 apps"** (wrong), the "Art Crafter's, uh" stumble,
the Craft Anything fumble + **"50,000 people / a million developers a day"** (unverified), the first GitHub-stars attempts, "It's a cycle… uh, one" restart,
"how long people are running—" restart, "the hype, that's why I'm telling you", first Amazon restart, "into," restart, "moving on to the test" + 18 s dead air,
"I'm going to write it down here", **Anthropic double-charge anecdote** (unverified), **Rust aside** (unsupported), 16 s dead air, **"Groqbot/Groqboard" routing providers** (couldn't identify),
747–919 s (slide aside, the first pass of sandbox/doctor which he repeats with the demo at 1065 s, step-list restarts), "clear, let's", the Cursor/"Grokbot" recommendation,
"One for, let's say", "Like npm, like, like npm, uh", the "and, and, and" ending, the first two Riemann takes, the duplicated outros.

## Visual plan (timeline)
0:00 face hook · 0:01.04 full-frame burst on "software factories" (Harnoor, Nov 30: the 7 AI Engineer software-factory talk thumbnails from his Excalidraw slide, faces pinned to his, 4 frames each, credit "THUMBNAILS: AI ENGINEER ON YOUTUBE") · 0:13 thumbnails slide → WTF slide · Not-this + Matt Pocock post ·
ArtCraft pages (held to clean frames) · Craft Anything + GitHub (45.9k stars) · whole-cycle slide · 5 s of Tížková's talk (YouTube, ≤5 s) · Not-1,000-agents slide ·
16-hours slide (held) · whiteboard hype vs reality (3:43–6:37) · Zach Lloyd slide · team slide · 16-hours slide → **HF: validation 40% → 80% (his prediction)** ·
two-jobs whiteboard · Coinbase slide · Claude Code "initialize a software factory" → triage prompt · agents.md whiteboard · best-practices slide (held) · /sandbox + npm ·
/doctor whiteboard · goal ≠ full automation (Zach Lloyd) · **HF: 11,000 PRs/month (≈367/day) vs 10/day** · **HF: P1–P3 human, P4–P5 one-click** · face outro.
Crops drop the menu bar, Dia's toolbar/URL row and the dock everywhere. Held frames replace: a Claude chat-history sidebar (cam 1068, 912), a desktop swipe with the weather widget (cam 1161), black app switches.

## Fact-check (Nov 29, 2026)
| Line | Verdict | Handling |
|---|---|---|
| ArtCraft guy "open sourced Adobe Photoshop, Premiere, 17 apps" / "open-sourced all of the Adobe apps" | **Wrong**: ArtCraft's 17 apps are its own Rust apps ("Seventeen apps. One craft."), not Adobe's | Cut. Pickup below |
| "used by 50,000 people", "million+ developers a day on his website" | **Unverified** | Cut |
| Craft Anything "open source any software like Photoshop, Final Cut" | **Loose**: repo says "understand how any software works, and craft your own" | Kept (page on screen says it). Optional pickup |
| "45,000 stars" | OK: GitHub shows 45.9k on screen | Kept |
| "Teresa from Factory" | Name: **Tereza Tížková** (Factory) | Name tag |
| "up to 16 hours" | OK as one example: her slide says "one customer mission… one example, not an average" | Held slide on screen |
| "40% verification, 60% build" | Loose: slide says validation 40% / everything else 60% in that one mission (secondary write-ups agree; primary transcript not found) | Kept; HF scene labels it "one 16-hour mission"; 80% labelled his prediction |
| "GitHub had CI/CD for 10+ years" | Loose: GitHub Actions is 2018/19; CI on GitHub via Travis since ~2011 | Kept, no note |
| Amazon "increasing friction to merge code" | **Supported**: Mar 2026 reports (FT via Ars/TechRadar): senior sign-off on AI-assisted changes after outages | Kept |
| "billion+ people rely on Meta" | OK (Meta reports 3B+ daily users) | Kept |
| "Anthropic: agents charged a user twice" | **Unverified** | Cut |
| Zach Lloyd "CEO of Warp" | OK | Name tag |
| Rust "faster on CPU, RAM" → 80% verification | Unsupported aside | Cut; prediction kept as his opinion |
| Coinbase CEO: more tokens, lower cost; GLM 5.2; cache hits 5%→60% | Matches his own slide ("Brian Armstrong / Coinbase, X, June 2026"); the original post wasn't re-checked | Kept, name tag. Re-check before using as a reel |
| "Groqbot / Groqboard" routing providers | **Couldn't identify** (ASR or a product I can't find) | Cut |
| /sandbox, /doctor in Claude Code | /sandbox real; /doctor auditing CLAUDE.md/AGENTS.md/skills per third-party docs, not confirmed in Anthropic's docs | Kept |
| "Claudia from Claude Code" (first pass) | Slide is Lydia Hallie (Anthropic) | That pass is cut |
| Riemann "solved by a math genius with Claude Code" | **Overstated**: Levent Alpöge's proof (with Claude) was *claimed* Nov 20, 2026 and Lean-certified Nov 21; not peer-reviewed; "Claude Code" specifically not confirmed (sources from img1769/img0047, not re-checked today) | Kept (closing line). Pickup below |
| "Half of AI Engineer videos are on software factories" | Hyperbole | Kept |

### Pickup lines to record (camera, same framing)
1. (replaces the cut ArtCraft claim, ~1:22) "ArtCraft built seventeen of its own open-source creative apps, like PhotoCraft, from scratch in Rust."
2. (optional, ~1:41) "Craft Anything studies how any app works, so you can build your own version of it."
3. (optional, ~7:21) "In one sixteen-hour mission Factory showed, validation took forty percent of the time."
4. (replaces ~14:47) "Just like Levent Alpöge's Riemann proof: Claude helped, but it took a great mathematician to get there."

Names checked: Tereza Tížková (Factory; AI Engineer site), Zach Lloyd (Warp CEO), Brian Armstrong (Coinbase CEO), ArtCraft / Craft Anything (github.com/storytold), Matt Pocock (on his slide).

## Audio
Voice −19.0 → −14 LUFS (+5.0 dB on every spine clip), raw LRA 5.5 LU (preview: 2:1 leveller + 5.6 dB makeup → mix −14.1 LUFS, LRA 3.0, peak −1.3 dBTP; in FCP add a compressor on the dialogue role to match).
Bed ES "Problem Solver" (Auxjack), −19.0 dB (≈15 LU under), hook 0–23.6 s and outro 14:47 to its natural end; nothing under demos.
SFX: 7 touch singles + Be Gentle on the burst, Small Gears tick on each of 10 chapter cards, Be Gentle into the first two data scenes.

## Not verified
- Watched as frames only (contact sheet + stills); not played through with sound.
- FCP import not visually checked beyond the open command.
- Privacy (Harnoor, Nov 30: "needs to be hidden for sure"): `scripts/privacy.py` blurs a teammate's first name, the AssemblyAI-Marketing org,
  the events-calendar repo, the DevRelCal chat title/folder path, the internal app URL and a stray "AssemblyAI" card, on lane 2 "Privacy"
  (12 ProRes 4444 clips). Found by Apple Vision OCR on 2 fps samples; boxes are the union per shot, ±0.5 s across cuts. Also swapped two
  shots for held frames: ArtCraft at 1:19 (a tab switcher with a Gmail thumbnail and a Raycast popup with a work GitHub link) and /sandbox at
  11:14 (Raycast popup + desktop swipe). Check: OCR over the finished preview at 4 fps in every affected range: 0 hits in 1,011 frames.
  Frames between the 4 fps samples were not checked by OCR.
- Cut tails set by the envelope rule, not by ear.

## Pillars (Harnoor, Nov 30)
Four broad pillars, delivered as standalone MP4s for Harnoor to place: `~/Movies/FCP/software-factory-longform/pillars/` (1920x1080, 24p, 4 s each, H.264 + AAC with
the reveal SFX: Ocular "Be Gentle" whoosh + Small Gears tick). Built in HyperFrames (`hf_pillars/index.html`, rendered as one 20 s comp and split).
00 all blurred (hook) · 01 WHAT IT IS (0:22) · 02 HYPE VS REALITY (2:48) · 03 HOW IT RUNS (6:37) · 04 BUILD YOURS (9:09).
Look: series black floor with violet glow, pixel grid + scanlines, drifting violet sparks, the conveyor with crates, a "SOFTWARE FACTORIES" roof;
reached pillars white, the current one violet, the rest blurred. Not added to the FCPXML.
Nov 30, update: pillars redesigned height-based (same baseline, 01 shortest → 04 tallest, dashed violet trend line over the capitals; the roof became a
"SOFTWARE FACTORIES" headline). `scripts/pillars_split.sh` cuts the five MP4s. `scripts/add_pillars.py` adds them to Harnoor's FCP export
(`~/Movies/FCP Exported/Software Factories, explained (long form v1).fcpxmld`, FCPXML 1.15, 14:45) → `~/Movies/FCP/software-factory-longform/
Software Factories, explained (long form v1) - updated.fcpxml` (project "… - pillars", no uid): lane 9 "Pillars" at 10.5 s, 22.58, 155.92, 383.79,
542.58 (his chapter-card times); chapter cards 01/04/05/08 and their ticks set enabled="0". Spine checked identical (49 clips); DTD 1.15 valid.
