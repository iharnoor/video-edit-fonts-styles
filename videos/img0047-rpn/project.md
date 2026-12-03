# IMG_0047: Software Factories part 5, "what is a software factory" with a 10x engineer (RPN pixel, HIGH CONTRAST, 9:16)

Built Nov 28, 2026 with `/fast --sister img0045-rpn` from `~/Downloads/software fact 2/IMG_0047.MOV` (130 s, HEVC portrait via rotation tag, 30 fps). Cut from `~/Movies/FCP/img0047-rpn-graphics/IMG_0047_clean.MOV`. **67.10 s**, no end card (Harnoor's IMG_0045 rule; the cheat sheet is delivered as `cheat_sheet.png` only).

## Episode number
Nobody says a part number in the take (the Hindi count-in is staging only). The default from the brief applies: **part 5** (`kit.EP = 5`, `SHOW_PIPS = False`, title "PART 5 SOFTWARE / FACTORIES"). IMG_0046 (parallel session) is presumably part 4.

## Format
An interview: Harnoor (glasses, jacket) leans into the lens and asks; the guest, introduced only as "10x Engineer" (not named, so no name or face card), answers from his chair in a wide shot. Harnoor closes. Series look unchanged from IMG_0045: ultraviolet #9B4DFF, conveyor/crab seam, title, SFX kit, "Problem Solver" bed, high-contrast LUT (baked in the MP4 only).

## Cut (word indices, edit/transcript.json)
96–113 face (Harnoor hook) · 115–128 face · 130–157 split ("Um" 129 skipped) · 158–180 split · 188–214 face · 215–250 split · 251–269 face · 270–302 face · 337–345 split (Harnoor) · 346–362 face (Harnoor, ends "You gotta be a level above it.").
Dropped: Hindi staging, count-ins, "No one is writing code anymore, but people-" false start, "Yeah.", "That's kind of what it is.", "Absolutely.", the three retakes of the Riemann line (kept the clean fourth take).

## Visuals (reel time)
| Time | Mode | Visual |
|---|---|---|
| 0.00–2.60 | face | Title "PART 5 SOFTWARE / FACTORIES", lane 3 |
| 2.60–3.40 | full | Engineers burst (img0038's: Wozniak, Stroustrup, Torvalds, van Rossum, Carmack, Dean) on "software factories", pinned to Harnoor's head |
| 10.17–20.40 | split | HyperFrames scene (hf/index.html, Harnoor asked for visuals on knowledge graphs / ontologies): AGENT box alone → graph nodes on "knowledge", edges on "graphs" → types + link labels on "ontologies" → dashed feeds into the agent on "agent" → INSTRUCTIONS.MD on "instructions" → GUARDRAILS.MD + dashed fence + stamp on "guardrails". Generic example graph (a shop app), drawn, no data |
| 20.40–26.20 | split | agents.md home page: "A simple, open format for guiding coding agents" marked on "Markdown", "README for agents" on "tell the agent" |
| 34.50–44.57 | split | Alpöge's note (alpo.ge/remark.pdf), two full paragraphs; "discovered a proof of the Riemann Hypothesis." marked on "proved" + magnified callout |
| 58.50–61.53 | split | Same note, "working with Claude" marked on Harnoor's "anyone with Claude" + callout |

Framing: Harnoor's IMG_0045 pass rules (splits 1:1, one shared transform; full face 1.03). Two people in one take, so `faces.py` now shares the split box **per person** (`cut.PERSON`). The guest's split framing at 1:1 shows head and torso (head ≈ 36% of the lower half; it's a wide shot and the rules forbid zooming past 1.0).
Note: the brief's "head ~70% of the lower half, blur fill on the sides" is the older IMG_0027 rule; PR #30 (his IMG_0045 pass) replaced it with 1:1, no strips, no blur fill, which is what's used.

## Fact-check
- FLAG "the Riemann hypothesis was just proved": Levent Alpöge (Anthropic) *claimed* a proof with Claude on Nov 20, 2026 (his note), Lean/Mathlib communities certified the formal proof Nov 21 (img1769-rpn sources). Not peer reviewed. My web searches today did not surface the announcement (they surface Anthropic's earlier zeta-zeros lower-bound result instead), so the status wasn't re-verified today.
- FLAG "one of the elite or arguably the best mathematician alive": overstated. Alpöge is a strong number theorist (2015 Morgan Prize, Harvard Society of Fellows) but not commonly called the best alive. Kept as the guest's opinion, no graphic on it.
- OK "written in Markdown files" for agents: AGENTS.md (agents.md: "simple, open format for guiding coding agents, used by over 60k open-source projects"), also CLAUDE.md.
- OPINION: "100x engineers build better verification loops", "K-shaped effect", "no one can write great code just with AI". No graphics.
- Not shown: "S-tier mathematician", "Joe Schmo".

## Audio
Voice −14.0 LUFS (LRA 2.9), bed −18.7 dB, 17 SFX (15.2/min), mix −13.9 LUFS, TP −1.3.

## Not verified
- Checked frames only (contact sheet, match-cut sheet, stills); not watched through with sound.
- The opening frame (0.0–~0.3 s) shows the guest at his desk before Harnoor leans into frame.
- Guest wasn't named, so no name tag or face card; ask Harnoor if he wants one.
