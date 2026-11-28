# IMG_0045: Software Factories part 3, Anthropic's Python → Rust migration (RPN pixel, HIGH CONTRAST, 9:16)

Built Nov 28, 2026 with `/fast` from `~/Downloads/IMG_0045.MOV` (145 s, portrait 30 fps), **sister `img0038-rpn`** (part 2). Harnoor: "high contrast style edit fast". Cut from `~/Movies/FCP/img0045-rpn-graphics/IMG_0045_clean.MOV`. 72.5 s of speech plus a 2.5 s cheat sheet = **75.0 s**.

## Style: high contrast (new, RPN pixel family)
The repo has no style named "high contrast", so this one is built in the RPN pixel family (`scripts/kit.py`, `scripts/lut.py`, `hf/index.html`):
- pure-black floor `#050505` with no dot grid and a faint violet glow; pure white type `#FFFFFF`; hard 8 px black shadows; white 4 px card borders
- **one accent: ultraviolet `#9B4DFF`** (new; not in the used list)
- captions: Pixelify SemiBold caps on a solid black box with a 3 px white outline; numbers and "CPU" in VT323 ultraviolet (Pixelify's C reads as O, so "CPU" looked like "OPU")
- grade `img0045-rpn.cube` (scripts/lut.py): crushed blacks (toe 0.045), an S-curve around 0.42, a soft shoulder above 0.80 so skin highlights never clip, shadows desaturated 35%. Baked into the MP4; in FCP add Custom LUT and pick the .cube.
- Series pieces kept from part 2: conveyor seam (redrawn white, one ultraviolet crate, and a pixel crab for Rust), title layout "PART 3 SOFTWARE / FACTORIES", no N-of-5 pips, gear/Weight/Be Gentle/touch SFX, "Problem Solver" bed, cheat-sheet end card. Accent and canvas changed, as asked.

## Visuals (reel time)
| Time | Mode | Visual |
|---|---|---|
| 0.00–2.73 | face (phone in hand) | Title, lane 3, above his head |
| 2.73–3.53 | full | Crab burst on "GitHub," (6 Commons crabs pinned to his face; Rust's mascot is a crab) |
| 10.97–22.73 | split | Anthropic post: header + the "98% of its tests … a quarter of inputs matched" paragraph, marked on "98%" (21.1) |
| 22.73–31.87 | split | HF parity chart: TESTS PASSED 98% vs INPUTS MATCHED 24% (fills on "24%", 26.3), MISMATCH on "inputs" (29.9) |
| 31.87–43.00 | split | Anthropic post: intro paragraph, "find where it differed … dispatch agents to fix those differences" marked + magnified callout (35.8) |
| 43.00–54.30 | split | HF results: inputs matched 24 → 99.6%, −20% median time to first token (47.2), −70% CPU per request (49.4) |
| 55.47–59.87 | split | github.com/erkamyaman/rust-anything (dark mode): "Rewrite your app in Rust, piece by piece" (57.6), Star 11.1k (58.8) |
| 72.53–75.03 | end | Cheat sheet |

## Cut (word indices, edit/transcript.json)
28–50 face · 51–58 face · 59–90 split (82–86 "oh, all tests are passing" skipped) · 99–108 · 124–135 · 148–177 · 178–190 · 213–221 · 227–231 split · 242–245 face (`END_AT` 121.25: "future" before "If") · 266–281 split · 282–325 face.
Dropped: count-ins, the "this is part-" false start, "That means everything should be working fine" repeats, "Hypothetically", the "memory is uh mem-" / "it's taking 70% CPU usage" stumbles, the stammered "And, and, and", "because, okay", and **"and the tests they had written, they were faked during the migration"** (see flags).

## Fact-check (primary: anthropic.com/research/migrating-api-to-rust, Nov 25 2026)
- OK "Anthropic migrated their whole API from Python to Rust": the Messages API, per Anthropic's own post.
- OK "98% tests are passing … only 24%": 98% of tests passed in April while about a quarter of inputs matched on production traffic (fig. 6 shows 24%). He says "only 24%" without saying 24% of what; the chart says INPUTS MATCHED.
- FLAG "within few weeks migrated the entire API": Claude wrote a first version of the core request path in about a week. Verification ran for months (April to August parity, Aug–Oct metrics).
- FLAG "the tests … were faked": the post says that auditing the ported tests found more than 100 weakened assertions, so tests had been changed in ways that let wrong code through. "Faked" overstates it, so that line was cut.
- FLAG "Their API is 20% faster": it's the median time to first token, down about 20%. The card says so.
- OK "70% less CPU usage per request": about 70%, per the post.
- FLAG "you're saving RAM as well": not in Anthropic's post. Only secondary coverage (TechRepublic, emergent.sh) gives "80% memory". No graphic.
- OK "Rust fastest growing language on GitHub": secondary coverage of Octoverse 2026 says Rust contributors +162% YoY, the fastest among the compared languages (TypeScript is still #1). GitHub's report itself not opened.
- OK "rust-anything with 10,000 stars": 11,097 stars on Nov 28 via the GitHub API (created Nov 16, 2026).
- "software factory, a new AI agent that compares input as well as tests": his framing of their verification loops (shadow traffic, agents fixing differences). Matches the post loosely.

## Audio
Voice −14.1 LUFS (LRA 2.4), bed "Problem Solver" at −18.9 dB (15 LU under), 20 SFX (16/min), mix −13.9 LUFS, TP −1.2.

## Not verified
- Checked frames only (contact sheet, match-cut sheet, stills). I didn't watch it through with sound. The "future" / "If" cut at 121.25 s was set from the envelope, not by ear.
- The crab boxes are hand-placed (Vision finds no face on a crab). Crab 3 sits slightly off the ring.
- The split pieces leave a side strip filled with the blurred copy (rpn split rule). This conflicts with the memory note "black, not blur fill". Swap if he prefers black.

## Harnoor's FCP pass before publishing (Nov 28 2026)
From his export `~/Movies/FCP Exported/IMG_0045 reel: Software Factories, part 3 (high contrast) (RPN pixel).fcpxmld`, compared with the delivered FCPXML (75.03 s down to 70.67 s):
| Change | Mine | His |
|---|---|---|
| Opening in-point | 16.93 s (0.23 s lead-in) | 17.13 s ("Rust" at 17.16) |
| Opening face | scale 1.197, pos (−5.55, −9.87) | **1.026**, pos (−1.69, −0.80) |
| Split clips 03–10 | 0.80–0.86 per piece, a different position on each, side strips with blur fill | **all 0.9995, pos (−0.01, −30.52)**: 1:1, no strips, one transform |
| Last face piece | 1.208, pos y −10.40 | 1.208, pos y **−0.84** (shot raised ~184 px) |
| "but only 24%." | kept, with a tick SFX | **cut** (piece 05: 4.73 → 3.07 s) |
| Cheat-sheet end card | 2.5 s | **deleted**: ends on the DM CTA, last swell trimmed to 0.43 s |
| Graphics, title, burst, captions | — | unchanged, re-timed only |
| LUT in FCP | not attached (MP4 only) | none attached |

The scripts now carry these defaults for the next sister: `cut.py` starts the opening piece 30 ms before the first word; `faces.py` gives every split piece one shared median box; `layout.py` uses splits at 1.0 never below cover (`SEAM_HEAD` 920, giving pos (0, −30.50)) and full face at 1.03 with the head top at ~280; `build.py` sets `END_CARD = 0`. The renders in `renders/` are from the delivered (pre-fix) cut. `edit/main/*.json` was regenerated with the new defaults and wasn't re-rendered.
