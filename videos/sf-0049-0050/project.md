# Software Factories part 6: Craft Anything (IMG_0049 + IMG_0050), two orderings (RPN pixel, HIGH CONTRAST, 9:16)

Built Nov 29, 2026 from `~/Downloads/software factory/`: two iPhone takes (IMG_0049 79.7 s at 120 fps, IMG_0050 69.0 s at 30 fps, both portrait via a −90° tag) and two screen recordings (10.24.07 AM, 57 s: getartcraft.com, Craft Anything, PhotoCraft; 10.25.15 AM, 204 s: the GitHub repo and his Claude session on it). Sister: `img0047-rpn` (part 5), with Harnoor's IMG_0045 FCP pass (splits 1:1 with one shared transform per take, full face 1.03, start on the first word, no end card). Cut from lossless remuxes in `~/Movies/FCP/sf-0049-0050/IMG_0049_clean.MOV` / `IMG_0050_clean.MOV`.

**Episode:** part 6. He says it in IMG_0049: "Welcome to part 6 of building your own software factory." (`kit.EP = 6`, `SHOW_PIPS = False`, no N/5 count.)

## Two versions (cut.py `REELS`)
- **`sf_part6_a` (62.0 s), hook-first, story order:** "Do you still remember this guy who open-sourced the entire Adobe Suite…" → how Craft Anything works → "software factory is a fancy term for verification loops" → Photoshop/Reader proof → "I quit using Photoshop…" → copy the code → CTA.
- **`sf_part6_b` (61.1 s), payoff-first:** opens on "Quit using Photoshop, started using his Photoshop, and it works like magic, lighter weight and in Rust", then the same story; drops the second "I quit" beat.

## Lines kept (word indices; a = IMG_0049, b = IMG_0050)
H a 28–67 face (laptop in hand: Brandon Thomas's LinkedIn, then getartcraft.com/apps; object beat, full face) · C a 68–139 split (79–87 stumbles skipped) · T a 140–149 face (thesis) · RE b 112–124 split · QI b 125–134 face (a only) / QH b 128–134 face (b's hook) · RU b 135–147 split · CP b 73–103 split · CTA a 172–182 face ("…the link in your DM").
Dropped: count-ins, retakes, both "50,000+ stars" lines (see fact-check), the four "what's special about his software factory? Number 1, it's the verification loops" takes (repeat the thesis), IMG_0050's CTA (IMG_0049's says "DM").

## Split-top inserts (screens.py; crops leave out the browser's tab sidebar, Claude's chat history, Raycast, download history and the macOS "downloaded from the Internet" prompt)
| Insert | Source | On the words |
|---|---|---|
| repo | 10.25.15 rec 8.6–10.7 s (0.4× speed), github.com/storytold/craft-anything header + About (45.6k stars visible) | "This guy used the reverse engineering harness which he built himself." |
| home | 10.24.07 rec 14.4 s, getartcraft.com Craft Anything page | "He calls it Craft Anything." |
| shape | 10.25.15 rec 150.2 s (0.6×), his Claude session: "The factory shape: Study → capture the target (screenshots at 3 widths…)" highlighted | "it takes screenshot of the original app … testing that" |
| pcstart | 10.24.07 rec still at 28.6 s, PhotoCraft start screen | "Let's say you're trying to clone Adobe app." |
| lessons | 10.25.15 rec 162.8 s, "The harness checks the work, not the agent" highlighted | "If the screenshots … match … verification passes." |
| apps | getartcraft.com/apps capture (headless Chrome, Nov 29): "Seventeen apps. One craft." + icon grid; PhotoCraft boxed on "Photoshop", PdfCraft on "Reader" | "the same software factory was used to reverse engineer Adobe Photoshop, Adobe Reader." |
| pcthumb | 10.24.07 rec still at 29.8 s, his own thumbnail open in PhotoCraft | "and it works like magic and lighter weight" |
| apps (Rust) | same capture, "built in Rust" boxed | "in Rust programming language" |
| prompt | 10.25.15 rec 37.6 s, his prompt "what can i learn from this repo for software factories and verification loops" + the agent working | "copy the code in your repo and learn from how he reverse engineers anything" |

Burst: img0046's six PD factory-worker photos on "software factory" in the laptop piece (a 6.9 s, b 14.6 s; b's burst is late because b opens on the Photoshop hook).

## Fact-check (Nov 29, 2026; GitHub API + README + getartcraft.com/apps)
- **FLAG "50,000+ stars" (said in both takes):** storytold/craft-anything has **45,604 stars** (9.0k forks). Cut from both versions; a pickup ("over 45,000 stars") would put it back.
- **FLAG "open-sourced the entire Adobe Suite, Photoshop, Premiere Pro":** ArtCraft did not open-source Adobe's code. It ships its own open-source apps written from scratch in Rust: PhotoCraft (82k stars, "open-source photo editor"), FilmCraft (19k, video editor), PdfCraft (22k), 17 apps in all. Kept as his framing (the laptop on screen shows the apps page); the apps card shows what they are.
- **FLAG "the same software factory was used to reverse engineer Adobe Photoshop, Adobe Reader":** the READMEs call PhotoCraft/PdfCraft "written from scratch" and Craft Anything a "clean-room engine". Whether PhotoCraft/PdfCraft were built *with* Craft Anything isn't stated in what I read. Not verified.
- **OK** Craft Anything = study the original (screenshots at three widths), a coding agent (Claude Code by default) builds, checks against the original, refines: README "How it works" and his Claude session.
- **OK** "in Rust": the repo is 100% Rust; ArtCraft apps page says "built in Rust".
- **NOT VERIFIED** "this guy" = Brandon Thomas, Founder/CEO of ArtCraft (shown on his laptop's LinkedIn, never said aloud). No name card added.
- His own experience ("quit using Photoshop … lighter weight") is opinion; no graphic beyond his own PhotoCraft screen.

## Not verified
- Checked frames (contact sheets, match-cut sheets, stills); not watched through with sound.
- Cut tails set from the envelope: "loops." → "Now" (valley, 43 ms: run-on speech) and "Reader." → "I" in version a (contig, 70 ms).
- Split framing follows the IMG_0045 1:1 rule (head ≈ 79% of the lower half, no blur fill). The brief's "≈70%, blur fill on the sides" is the older IMG_0027 rule that PR #30 replaced.
