# IMG_0046: Software Factories part 4 (RPN pixel, HIGH CONTRAST, 9:16)

Built Nov 28, 2026 with `/fast` from `~/Downloads/software fact 2/IMG_0046.MOV` (203 s, portrait via −90° tag, 30 fps), **sister `img0045-rpn`** (part 3, with Harnoor's FCP pass from PR #30 applied: splits 1:1 one shared transform, full face 1.03, opening starts on the first word, no end card). Cut from `~/Movies/FCP/img0046-rpn-graphics/IMG_0046_clean.MOV`. **65.77 s.**

The take is an interview: Harnoor (off to the side, leans into frame at the start) asks; a guest in a black tee answers, wide shot. The guest is never named, so no name or face card. The Hindi back-and-forth (122–200 s) is dropped except the guest's two English answers. Episode number: never said in the take, so **part 4** (default).

Changed vs part 3: `EP = 4`, the cut, the visuals, the cheat-sheet rows (rendered, off the timeline), the burst photos, the title position (low, y 1330/1450, dark band from the bottom: Harnoor's face fills the top of frame during the hook). Accent, seam (conveyor, incl. part 3's pixel crab), SFX, bed, caption box unchanged. `SHOW_PIPS = False`.

## Visuals (reel time)
| Time | Mode | Visual |
|---|---|---|
| 0.00–2.23 | face | Title "PART 4 SOFTWARE / FACTORIES", lane 3 |
| 2.23–3.03 | full | Burst on "software factories": 6 wartime assembly-line workers (LoC/OWI/NARA, PD) pinned to the guest's face |
| 10.93–17.20 | split | agents.md page: "README for agents" (markdown, 14.6), "context and instructions" + callout (instructions, 15.8) |
| 30.47–34.11 | split | IBM Think headline: "claims AI helped solve" (proved, 32.7), "167-year-old math mystery" (Riemann, 32.9) |
| 34.11–41.30 | split | Clay: "one of the seven Millennium Prize Problems" (34.1) |
| 50.60–59.87 | split | HyperFrames K-shape: trunk, BETTER BEFORE (52.8), EVEN BETTER branch (54.2), WORSE branch (57.7), big K (59.0) |

## Cut (word indices, edit/transcript.json = speaker-labelled re-run with keyterms; v1 in transcript_v1.json)
49–65 face (Harnoor) · 76–96 face · 127–147 split · 172–189 face · 190–206 face · 215–232 split (216–218 skipped) · 233–252 split · 253–256 face (END_AT 89.76) · 277–301 face · 322–352 split · 439–451 face (END_AT 150.36) · 586–589 face (END_AT 192.48).
Ends on "Verification loops, that's it." (no CTA in the take).

## Fact-check
- FLAG "No one is using Claude anymore" (Harnoor's hook): hyperbole/provocation, not a claim to show. No graphic.
- FLAG "we spend about 30 to 40% of time writing markdown files": the guest's own anecdote, unverifiable. No number card; the agents.md page shows what such files are.
- FLAG "one of the mathematicians just proved the Riemann Hypothesis": Levent Alpöge's proof (Nov 20, 2026) is claimed and certified by the Lean/Mathlib communities (Nov 21), not peer-reviewed; no Clay prize. Card uses IBM's "claims" headline. (Sources from img1769-rpn's fact-check, not re-checked today.)
- OK "one of the Millennium Problems": Clay lists RH as one of the seven Millennium Prize Problems.
- "Only 10x developers … K-shaped": opinion. The K chart has no numbers.
- "Software factory = cloud agents with the right loops of verification": the series' own definition.

## Audio
Voice −14.0 LUFS (LRA 2.7), bed "Problem Solver" −18.6 dB (15 LU under), 18 SFX (16.4/min), mix −13.8 LUFS, TP −1.3.

## Not verified
- Checked frames only (contact sheet, match-cut sheet, stills); not watched through with sound.
- Three cut tails set from the envelope, not by ear: "developers," → "people" (89.76), "verification." → "It'll" (150.36: no clear dip; a faint "I" onset is possible), "it." → Hindi "एक" (192.48).
- Speaker labels in the Hindi section are unreliable; I assumed the two English answers kept (439–451, 586–589) are the guest's.
- agents.md capture taken today; "60k open-source projects" is the site's own number.
- Splits follow Harnoor's IMG_0045 1:1 rule (no blur fill). On this wide shot the guest's head is small in the lower half (~20% of it), not the ~70% from the older IMG_0027 rule in the brief.

## Update: origin/main 06dc6b4 (PR #30 + PR #29)
origin/main matches the PR #30 branch exactly (PR #29 "layer every overlay" was already in it), so no rule changed. One fix for PR #29's "never merge two overlays into one clip": the IBM and Clay cards were one graphics clip; `build.py` now cuts a graphics run wherever its card changes and `finish.py` names each clip by content (lane 1: burst, agents.md, IBM, Clay, K chart). Re-rendered, DTD OK, re-opened in FCP (this imports a second project next to the first one).
