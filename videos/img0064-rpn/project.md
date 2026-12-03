# IMG_0064: "inference guys just repackaging?" (fast RPN, high contrast, two orders)

Source: `~/Desktop/IMG_0064.MOV` (2:56, iPhone portrait via -90 rotation tag, 30p), cut from the lossless remux
`~/Movies/FCP/img0064-rpn-graphics/IMG_0064_clean.MOV`. Sister: img0056-rpn (img0045 framing: splits 1:1, face 1.03).
Accent: **cache coral #FF6F59** (new). Seam: a GPU memory bar (VRAM cells: full / coral KV cache / hollow free). Bed:
"Problem Solver" (Auxjack), 15 LU under the voice. SFX: Ocular (mouse-click tick, weight whoosh, burst singles).

## Cold open (hook)
Nikhil Kamath, "Who's Paying for the AI Boom—and Can It Last? | WTF is AI?" (youtube.com/watch?v=YU-RrDdyx34).
Downloaded only 32:38-32:56 (`yt-dlp --download-sections`) into `~/Movies/FCP/img0064-rpn-graphics/yt_dl_untrusted/`.
Used **32:44.10 -> 32:50.43** (190 frames, 6.33 s): "The inference guys are just repackaging compute, open source models,
and selling it, right?" His close-up cuts to a wide shot at 32:50.40, so the last frame holds 1 frame while "right?" finishes.
The whole line is 6.3 s, not 5 s: cutting to 5 s would clip "The inference guys" or "right?".
Framed square card with a coral rim, credit tag "NIKHIL KAMATH · WTF IS AI?" + his line as captions (`credit.mov`, lane 4),
his own audio (levelled -2.8 dB to -14 LUFS). `scripts/opener.py`.

## Orders
Harnoor (Nov 30, via the parent session): keep "inference engineering, which is another hot field right now" in every
version and make it the title. Where it lands is what the two orders vary.
- **a, claim first, hot field as the payoff (66.2 s + 6.3 s hook):** Nikhil -> "Absolutely wrong. It seems easy that buy a
  bunch of GPUs and put open source models on them and start selling. The truth is there's layers of things you have to
  do." -> 01 GPU utilization -> 02 KV cache -> 03 latency vs throughput -> "so that's why downloading models is the easy
  part, but inference engineering, which is another hot field right now, is the tough part." -> "Send it to a friend who
  wants to become an inference engineer." No $500K line.
- **b, hot field first (68.0 s + 6.3 s hook):** Nikhil -> "Absolutely wrong." -> "downloading models is the easy part, but
  inference engineering, which is another hot field right now, is the tough part." -> "Companies are paying 500K for
  inference engineers." -> "It seems easy ... layers of things you have to do." -> the three layers -> CTA.
Dropped: count-ins, "Let's try one more time", five false starts of "Number 3", two "Number 2, KV cache" takes, "Think
about it." after GPU utilization, "Let me show you how to become one / the skills needed" (the reel lists challenges, not
skills), and the wrong parts of the batching sentence (below). b: "wrong." runs into "That's", cut at the 163.62 s dip.

## Visuals
- Title (lane 3, own layer): "INFERENCE ENGINEER / HOTTEST FIELD?" from frame 0 over the hook, until the burst (a, ~3 s in)
  or the end of "Absolutely wrong." (b). He says "another hot field", so the title asks it as a question.
- Burst: six NVIDIA H100 photos (Geekerwan, CC BY 3.0, Commons; `assets/burst/SOURCES.json`), 4 frames each, on "GPUs" (both).
- Chips 01/02/03 (lane 4, one clip each) on "Number 1/2/3".
- vLLM blog "Easy, Fast, and Cheap LLM Serving with PagedAttention" (June 20 2023), the KV-cache paragraph whole, marks on
  "Its size depends on the sequence length," / "waste 60% – 80% of memory" / "...KV cache presents a significant challenge."
- Own HyperFrames chart (`hf/index.html`) on the takeaway: vLLM blog's first chart, LLaMA-7B on one A10G, req/min:
  HF Transformers 8.3, TGI 50.4, vLLM 112.2 -> 13.5X. Text labels, no logos (he names none of the three).

## Fact-check flags
- "Inference guys are just repackaging" (Nikhil's question): partly true. Together, Fireworks, Baseten etc. do serve open
  weights on rented GPUs; the margin is the serving engineering. His rebuttal is reasonable.
- **"$500K for inference engineers" (b only): overstated as a norm.** OpenAI's Model Inference posting lists base pay up to
  $500K; most inference postings found (Perplexity, xAI, Thinking Machines) top out at ~$440-485K base; total comp of
  $500K+ is a frontier-lab / senior number. No graphic on it. Safer wording: "up to 500K at the top labs".
- **Batching line corrected by cutting:** "do the compute one time and send the answers" and "you are saving tokens" are
  wrong. Batching runs many different requests through one forward pass (sharing the weight reads); every user still gets
  their own tokens, and it saves GPU time per token, not tokens. Reusing one answer for similar questions is caching.
  Both phrases are cut; "you could batch it ... the challenge is adding delay for your customers" stays (true).
- "RAM is always full" with a local open model: exaggerated; a big model fills most of a MacBook's unified memory.
- "Utilize compute ... for actual mathematics": fair: LLM decoding is memory-bandwidth-bound, so the math units idle.
- KV cache grows with the conversation and can eat GPU memory: correct (vLLM post).

## Not verified
- The exact second offsets of the yt-dlp section start (assumed 32:38.00; ±0.1 s).
- The guest's identity in that episode (Nikhil asks the line; not needed for the credit).
