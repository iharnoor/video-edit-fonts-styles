# Software Factories reels (4 × 9:16, cut from the long form)

Built Dec 1, 2026 from the Software Factories long form (`../software-factory-longform/`, Harnoor's FCP export `~/Movies/FCP Exported/Software Factories, explained (long form v1).fcpxmld`, 14:45).
No newer Software Factory export exists in `~/Movies/FCP Exported/` (newest: Nov 30 10:07 + the "pillars" render), so his Nov 30 cut is the reference: every reel line is inside his kept spine except the two hooks marked below.
Sources: `~/Downloads/soft factory/IMG_0059.MOV` (camera, 1920x1080 24p, −180° tag) and the screen recording (name has a narrow no-break space before "PM"; `cut.SCREEN` finds it).
Screen time = camera + 1.4145 − 7.3e−6·t + 0.0338 (the long form's sync).

Deliverables: `~/Movies/FCP/software-factory-reels/<reel>/` = `<reel>.fcpxml` (1.14, 24p, DTD-valid), `<reel>_preview.mp4`, `title.mov`, `captions.mov`,
`run_NN_*.mov`, name cards, `<reel>.srt`, `caption.txt`, `stills/`, `<reel>_contact.jpg`, `<reel>_matchcut_cuts.jpg`.

| Reel | Length | Title (lane 3) | Hook line (his words) | Camera source | His long-form time |
|---|---|---|---|---|---|
| `prs` | 49.9 s | META CAN'T MERGE / 11,000 PRS | "If you work at Meta, Google, you cannot merge 11,000 PRs without looking at the code." | 320.8–481.4 | 3:31–5:58 |
| `notthis` | 39.2 s | WTF ARE SOFTWARE / FACTORIES? | "Everyone is creating their software factories, but no one really knows what are software factories." (the long form's own opener) | 5.3–10.3, 29.5–32.7, 65–87, 215–227, 256–260.5 | 0:00, 0:24–0:48, 2:00–2:34 |
| `sandbox` | 52.0 s | ONE BAD PACKAGE, / STOLEN KEYS | "What if someone in a package puts malicious code and gets your API keys?" (cam 829, from his first sandbox pass, which the long form cut) | 829.5–836.4, 1094.8–1159.3 | 11:1x–12:18 |
| `tokens` | 46.2 s | MORE TOKENS, / LOWER COST | "Does that mean people who have more Claude Code tokens have an advantage? Yes, but no." | 671.4–737.2 | 8:13–8:53 |

## Style
`/fast` RPN pixel, Software Factories series high-contrast look (sf-0049-0050 kit, crab off): #050505 floor, white Pixelify caps, VT323 numbers, ultraviolet #9B4DFF,
the conveyor seam with violet crates, white-outlined caption box, "Problem Solver" bed 15 LU under the voice, Ocular tick / Weight whoosh / Be Gentle + touch singles.
Grade = the long form's `software-factories-high-contrast.cube` (baked into the preview; in FCP add Custom LUT on the camera by hand).
Framing (Harnoor's IMG_0045 pass, landscape camera): split = scale 1.0 (FCP 1.7778), one shared transform per reel (median Vision box), source top 20 px behind the seam;
face = 1.25× centred on black (title above, captions below). Open areas black, no blur fill. Start on the first word, end on his last line (no cheat sheet; no CTA in the source, see pickups).
Title rule addition: words with a C (and digits) go in VT323 violet, because Pixelify's C reads as O at title size ("CAN'T", "COST", "PACKAGE"); FACTORIES stays Pixelify (series).

## Hooks and bursts (match cut at ~2 s, inside the opening face piece, title until the burst)
- prs: burst on "merge" (2.67 s): Zuckerberg, Pichai, Zuckerberg, Jassy, Zuckerberg (5 × 5 frames; Commons CC BY; Jassy from `assets/burst/SOURCES.json`, others from free-claude-code-reels).
- notthis: the long form's own burst (7 AI Engineer software-factory talk thumbnails) on the second "software factories" (4.08 s, 3 frames each: the piece ends at 5.0 s).
- sandbox: same thumbnail burst on "malicious" (2.50 s, 3 frames each).
- tokens: AI-lab leaders (Altman, Amodei, Huang, Nadella, Pichai, Zuckerberg; CC BY) on "people who have more Claude Code tokens" (3.17 s).

## Visuals (top half)
- prs: TechRadar Pro, Mar 11 2026 "Amazon is making even senior engineers get code signed off…" (headless capture, bullet "Senior human oversight now required for code changes" marked) + name card "Amazon"; then his whiteboard (hype vs reality) live.
- notthis: his "Not this" slide (still), Matt Pocock's post on his slide (still), the whole-cycle slide (still, credited after Tereza Tížková).
- sandbox: npmjs.com live; Claude Code input box only (stills at cam 1137 / 1150): the crop keeps out the window title (DevRelCal) and the "events-calendar" scaffold text. No teammate name or repo is in any frame (checked on the stills, not by OCR).
- tokens: his Coinbase slide: chart crop, then the bullets crop (GLM 5.2, cache 5% → 60%); name card "Brian Armstrong · CEO, Coinbase".

## Cut notes
Skipped: "without," (883), repeated "without approval" (1076–77), "2," (1255), "like, like npm, uh," (2795–98), "to," (2858).
Never used: the AssemblyAI-credits aside (2753–60, his employer), "Groqbot"/"Groqboard" routing providers (1790–1812, 1829–46), the ArtCraft 17-apps / 50,000 / million-a-day lines, the Anthropic double-charge story, the Rust aside, the Riemann line.

## Fact-check
| Line | Verdict | Handling |
|---|---|---|
| Amazon "increasing friction to merge code to production" | Supported: senior sign-off on AI-assisted changes after March 2026 outages (TechRadar, Ars, PC Gamer; scope varies by outlet; Computerworld says 90 days) | TechRadar page on screen |
| "Meta, Google cannot merge 11,000 PRs without looking at the code" | His opinion; "11,000 PRs a month" is the influencer claim on his whiteboard | Kept as opinion |
| Coinbase: more tokens, costs going down; GLM 5.2; cache 5% → 60% | Matches reporting of Armstrong's X post (AIM Jun 29 2026: "cut our AI spend nearly in half, while our token usage continues to grow"; GLM 5.2 and Kimi 2.7 as defaults; "cache hit rate went from 5% to 60% in LibreChat") | Kept. **The original X post itself was not opened**, so the chart on his slide is checked against coverage only |
| "Chinese open-source models" | GLM (Zhipu) and Kimi (Moonshot) are Chinese open-weight models | Kept |
| /sandbox in Claude Code, allow/deny domains | Real (long-form check) | Kept |
| "16 hours" | One example mission on Factory's slide, not an average (long-form check) | Kept, face only, no number card |
| Matt Pocock post | On his slide, Nov 16 2026 | Kept as his slide |

## Pickup lines (optional)
1. CTA for all four (none exists in the source): "Full breakdown of software factories is on my channel." Record full face, same framing; append as the last piece.
2. Optional cleaner sandbox hook (only if he wants it): "One bad npm package can steal every API key on your machine."

## Not verified
- Watched as frames (contact + match-cut sheets, stills), not played through with sound.
- FCP import checked only by `open -a`.
- Coinbase original post not opened (see table).
- Cut tails set by the envelope rule, not by ear.
