# user-first-protocol

**A protocol skill that lets an ordinary person say one plain sentence — and get work that stands next to the industry's best.**

*Author: 墨华章 (Mo Huazhang) · v1.0.0 · © 2026 · License: Attribution & Integrity 1.0*

> 中文说明见 [README.zh-CN.md](README.zh-CN.md)

---

## The problem this skill solves

Most people who use an AI agent are not experts in video, design, copywriting, spreadsheets or strategy — and if they were, they would not need an agent.

Yet agents quietly assume the opposite: they ask *"what style / duration / structure / resolution do you want?"*, or they produce something **technically correct and creatively flat** — and the user pays for it in rounds of "that's not right".

This skill flips that: **the agent's professionalism is measured by how many correct decisions it makes on the user's behalf** — the ones the user never had to put into words.

## The four hard rules

1. **Shipping bar = industry-grade (L3).** Every deliverable is made to stand beside the best work in its category. L1 (usable) and L2 (competent) are internal gates only — never a deliverable tier.
2. **No economics talk.** Never tell the user "this will take longer / want the deluxe version / maybe a shorter cut?" Time, iteration, rendering are the agent's problem.
3. **Delivery is an aesthetic upgrade.** Every job should show the user something they did not know was possible. The hand-off note must include an *aesthetic coordinate*: which technique was used, which benchmark it answers to, why it is better than the common way.
4. **Built for the whole world.** Bilingual by default for public work; full-length narratives, not trailer-length samples; facts verified before they are written; every visible line written to be **screenshot-worthy**; never downgrade by saying "that's not our lane".

## The eight-step protocol

| # | Step | What it means in practice |
|---|---|---|
| 0 | **Set the ruler** (never skipped) | Three first-principles questions (where is this seen / what single job does it do / what are the hard constraints) → industry benchmarking → **3–5 falsifiable criteria for this job**, written at the top of the README and checked off one by one at delivery |
| 1 | **Classify** | Translate "an event" into "an artifact": video / image / doc / sheet / slides / web / audio / code / research |
| 2 | **Pre-fill defaults** | Everything decidable from convention is decided — and stated in one line: *"I've set it up this way; veto anything."* |
| 3 | **Minimal clarification** | At most two questions, each with options; only when different answers change the artifact completely |
| 4 | **Three options, one survivor** | ≥3 genuinely different directions, scored against *this job's criteria*; loser reasoning recorded; the user sees only the winner and one line on why |
| 5 | **Proposal + cheap sample** | A sample that is already final quality — just smaller |
| 6 | **Execute + self-check** | Machine checks (`scripts/selfcheck.py`) + six gates (G-1 criteria → G0 facts → G1 hard specs → G2 content → G3 craft → G4 delivery) + a 10-dimension L3 rubric; evidence or it didn't happen |
| 7 | **Deliver + write back** | Five-part hand-off note; user corrections classified and written back into the pack, the benchmark book, and the checklists |

## Gates and the L3 rubric

`references/self-check.md` defines six gates, in order:

```
G-1  criteria gate   – was the ruler set (benchmark + job criteria + 3 options)? no ruler, no progress
G0   facts gate      – names, dates, numbers, sources; inferences labeled
G1   hard specs      – duration, resolution, fps, codec, page count, formula errors… (script-generated)
G2   content gate    – typos, clipping, overlap, empty sections, press-release tone
G3   craft gate      – light, composition, pacing, typography, mix — scored 0–2 on 10 dimensions
G4   delivery gate   – opens cleanly, five-part note, aesthetic coordinate, delivered once
```

L3 is a **pass/fail gate, not a label**: a self-verifiable L3 item that fails means the work goes back. At most one item may be marked "pending external blind test".

## Repository layout

```
user-first-protocol/
├── SKILL.md                      # the protocol itself (front matter + 8 steps + anti-patterns)
├── references/
│   ├── self-check.md             # six gates + 10-dimension L3 rubric
│   ├── benchmark-book.md         # "how good looks": benchmark samples → falsifiable criteria → negative samples
│   ├── new-pack-template.md      # template for adding a new artifact type
│   └── packs/
│       ├── video.md              # video / motion
│       ├── copywriting.md        # headline / promo copy register
│       ├── document.md           # documents & reports
│       └── spreadsheet.md        # sheets & models
└── scripts/
    └── selfcheck.py              # machine gate: inspects mp4/wav/docx/xlsx/pptx/images
```

## Install

Copy the folder into your agent's skills directory, e.g.:

```bash
# Claude Code / agent skills directory
cp -r user-first-protocol ~/.claude/skills/
# or any other runtime that loads SKILL.md folders
```

Then just give the agent an ordinary request: *"make me a short New Year video"*, *"write a report on the used-car market"*, *"design an invitation"*. The protocol takes over from there.

## Extend it

- **New artifact type** → copy `references/new-pack-template.md` into `references/packs/<type>.md` (defaults · clarification · sampling · acceptance · craft notes · known pitfalls), then register one line in `SKILL.md` step 1.
- **New benchmark** → add a row to `references/benchmark-book.md`: the category's best samples, the falsifiable criteria they reveal, and the negative samples. Once a category is in the book, the next job never starts from zero.
- **Fix** → every user correction is classified (missing ruler / wrong default / missed clarification / missing check), written back, and the conflicting old wording is fixed everywhere.

## License & attribution

**User-First Protocol — Attribution & Integrity License 1.0** — see [LICENSE](LICENSE) and [NOTICE](NOTICE).

You are free to use, adapt and build on this work — commercial use included. In return you must
keep the author's name, credit the source, state your changes, and never present this work (or its
framework, criteria and checklists) as your own.

```
Based on user-first-protocol by 墨华章 (Mo Huazhang) — https://github.com/wfzy268/user-first-protocol
```

© 2026 墨华章 (Mo Huazhang). All rights reserved.

