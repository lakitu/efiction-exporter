# eFiction Exporter — Ways of Working

> **Purpose:** a lightweight, solo-friendly way to *direct your own work* so this project
> gets finished. Plain-language coaching, not ceremony. Companion docs:
> [`ROADMAP.md`](./ROADMAP.md) (your backlog) and [`ARCHITECTURE.md`](./ARCHITECTURE.md)
> (what each ticket must realize). No new tools required — a text file and 20 minutes a week.

---

## 0. The one enemy this process is built to beat

You've told us your failure mode: you **dive into code and get bitten ~60% of the way in.**
That is not bad luck and it is not a discipline problem. It has a mechanical cause: work gets
built **broad but not deep** — lots of half-finished pieces, none of them proven end-to-end —
so the integration pain, the wrong assumption, the "wait, this doesn't actually fit" all pile
up and detonate *at once, late*, when they're expensive to fix.

Everything below is one idea applied over and over: **surface the bite early, while it's
cheap.** You do that by working in thin end-to-end slices, finishing one thing before starting
the next, and checking each thing against a real, external test the moment you think it's done.

You don't need to "believe in agile." You need these seven ideas and nothing else.

---

## 1. Seven ideas that actually help a solo dev

Each one below: what it means (plain), why it beats *your* 60% bite, and how you'll use it here.

### 1.1 Backlog
**What it is:** the single ordered list of everything you haven't built yet. Not a wish-cloud
in your head — one written, ordered list.
**Why it beats the bite:** an ordered list forces *dependency order*, so you never discover at
60% that the thing you skipped was load-bearing.
**Here:** `ROADMAP.md` **is** your backlog. It's already in dependency order (M0 → M5, T1 →
T19). Each `- [ ]` line is one **ticket** (one unit of work). Don't rebuild it elsewhere —
point at it.

### 1.2 Vertical slice  ← the star
**What it is:** build a thin thread that runs through *every* layer end-to-end, instead of
building one layer completely across. A vertical slice for this project = "one URL goes all
the way to one valid `.epub`," even if it only works for a single site with a hand-written
recipe. A *horizontal* slice = "a perfect Fetcher, but nothing downstream runs yet."
**Why it beats the bite:** the 60% detonation *is* the moment layers first meet. A vertical
slice forces that meeting on **day one**, when the blast radius is tiny. If your fetch, ops,
executor, and epub builder are going to disagree, you want to find out with 200 lines written,
not 2000.
**Here:** this is why the roadmap opens with **M0 — a walking skeleton.** M0 is deliberately
the *least* impressive, *most* end-to-end thing: no AI, one site, a recipe you type by hand —
but a real `.epub` a reader can open. Respect that. Do not make any layer "nice" before the
whole thread is green.

### 1.3 Iteration (a.k.a. sprint / timebox)
**What it is:** a fixed, short stretch of calendar time — **use one week** — in which you
commit to a small, coherent goal and *don't* change the goal mid-stream. "Timebox" means the
**time is fixed and the scope flexes**: when the week ends, whatever's unfinished rolls to next
week; you never extend the week to cram it in.
**Why it beats the bite:** a fixed edge forces you to pick a *finishable* goal and to notice,
every week, whether reality is matching the plan. That weekly reckoning is the earliest place
the bite shows up as "I planned five tickets and finished one."
**Here:** one-week iterations. **Iteration 1's goal = ship M0.**

### 1.4 Right-sizing (task breakdown)
**What it is:** splitting a ticket until each piece is something you can finish in **a day or
two**. The test: *can you state, in one sentence, the checkable thing that will be true when
this piece is done?* If you can't, it's too big — cut it smaller.
**Why it beats the bite:** big vague tasks hide their surprises until you're deep inside them.
Day-sized tasks surface a wrong assumption within a day, not a fortnight.
**Here:** §2 slices every M0 ticket for you.

### 1.5 WIP limit (Work In Progress)
**What it is:** a hard cap on how many things are "in progress" at once. **Yours is 1.** Exactly
one ticket may be in Doing at any time. Finish it (to its Definition of Done) before anything
else starts.
**Why it beats the bite:** three half-done tickets *is* the broad-not-deep pattern that
detonates at 60%. WIP=1 makes broad-not-deep physically impossible: nothing gets abandoned at
80% because you're not allowed to start the shiny next thing.
**Here:** one card in the Doing column. Always.

### 1.6 Definition of Done (DoD)
**What it is:** the checklist that separates "works on my machine, probably" from "actually
done." An **external, falsifiable** check you can *run*, not a feeling.
**Why it beats the bite:** "done-ish" work is where the bite hides — the chapter that silently
dropped, the epub that opens for you but fails validation. A real DoD drags that failure into
the light *per ticket*, so it can't accumulate to 60%.
**Here:** you get two levels — a **global DoD** every ticket must pass (§2.7), and each
milestone's **Verify** line from the ROADMAP as the milestone's DoD / demo. Note how well this
fits the whole architecture: the project's central enemy is *"a scraper that silently emits
plausible garbage,"* and your DoD is the personal-workflow version of the same defense.

### 1.7 Retro (retrospective)
**What it is:** a 10-minute look **backward** at the end of each iteration. Three questions,
written down: *What went smoothly? Where did I start to get bitten? What one thing do I change
next week?*
**Why it beats the bite:** this is your early-warning radar. The 60% bite always sends
tremors first — a little rework here, a "huh, that didn't fit" there. The retro is where you
catch the tremor in week 2 instead of the earthquake in week 6.
**Here:** every Friday, three lines in a file. That's the whole ceremony.

*(Deliberately omitted because you're solo: team standups, planning poker, story points,
velocity charts, sprint-review audiences. They coordinate multiple people. You are one person.
Adding them would be exactly the "dogma and filler" this project doesn't need.)*

---

## 2. Your first iteration — M0, the walking skeleton

**Iteration goal (say it out loud):** *An AO3 URL goes in; a valid, readable `.epub` comes out
— no AI, one hand-written recipe.*

**The demo that ends this iteration = ROADMAP's "Verify M0":**
> `run <AO3 url>` opens in a reader **and** `epubcheck` passes; full chapter count present;
> images stripped-but-recorded.

Pull the M0 tickets **in order** — they're already dependency-sorted. WIP=1: finish each
ticket's DoD before the next enters Doing. Below, each ticket is sliced into day-sized pieces
and given a one-sentence Done.

> A ticket's DoD is **its own** checkable line *plus* the global DoD in §2.7. The milestone
> Verify above is the DoD for M0 *as a whole* (it lands with T5).

### T1 — `Page` / `Fetcher` seam + static fetch
*The one seam that's expensive to retrofit — the roadmap puts it first on purpose.*
- **Slice 1a:** define `Page` (frozen dataclass: `url`, `html`) and the `Fetcher` Protocol
  (`fetch(url, mode="static") -> Page`), matching ARCHITECTURE.md's signatures.
- **Slice 1b:** one static `Fetcher` that wraps the existing urllib fetch from
  `extract_fields.py` behind `.fetch()`.
- **Done when:** `fetch(<a real AO3 chapter URL>)` returns a `Page` with non-empty `.html`,
  proven by one smoke test; ops will receive a `Page`, never a raw `str`.

### T2 — `Recipe` dataclass + JSON `Store`
- **Slice 2a:** `Recipe` and `Step` frozen dataclasses per ARCHITECTURE.md.
- **Slice 2b:** `Store` Protocol + a JSON-file implementation (`load(domain) -> Recipe | None`,
  `save`).
- **Slice 2c:** hand-write the AO3 recipe by translating the existing `website_formats.json`
  AO3 entry into the `Recipe` schema (metadata selectors; a `navigation` step; a `body` step;
  `images` = record-urls; leave `invariants` empty until M1).
- **Slice 2d:** validate on load with pydantic/jsonschema at the trust boundary — a malformed
  recipe is **rejected loudly**, not half-loaded.
- **Done when:** `Store.load("archiveofourown.org")` returns a valid `Recipe` read from disk,
  and a deliberately-broken recipe file is rejected with a clear error.

### T3 — Core ops (pure functions + registry)
First, **save one real AO3 page to disk as a test fixture** (an HTML file you wrap in a
`Page`). Every op test feeds it that fixture — no network in tests. Then one op per slice:
- **3a:** `extract_metadata(page, params) -> Metadata`
- **3b:** `find_toc(page, params) -> list[str]` (chapter URLs)
- **3c:** `extract_body(page, params) -> str` (the chapter body)
- **3d:** `follow_next(page, params) -> str | None`
- Register all four in the ops `dict`.
- **Done when:** each op is **pure** (no fetch, no I/O — the executor does fetching), is
  registered, and has a unit test that feeds the saved-page fixture and asserts the extracted
  value; the test run is green.
  *(Open fork — see §5: does XHTML sanitizing live here in `extract_body`, or in `build_epub`
  at T5? Don't guess; it's queued for the Architect.)*

### T4 — `replay(...) -> Story`  ← M0's integration point (highest bite risk)
This is where the layers meet, so slice it thin and prove each path:
- **4a:** the **TOC path** — fetch entry → `find_toc` → fetch each chapter URL →
  `extract_body` each → assemble `Story` (chapter order preserved).
- **4b:** the **next-paginated path** — fetch entry → `extract_body` → `follow_next` → loop
  until `None`.
- **4c:** assemble `Metadata` + `Chapter`s into a `Story`.
- **Done when:** `replay(recipe, entry_url, …)` returns a `Story` whose **chapter count
  matches the source work**, for both a TOC-style AO3 work and a next-paginated one; ops stayed
  pure, the executor owned the fetch loop.
  *(Open fork — see §5: whether "both paths" needs one hand-written recipe or two is queued for
  the Architect. If unanswered when you reach T4, build the **TOC path first** — it's AO3's
  default — and don't invent a second recipe on a guess.)*

### T5 — `build_epub(story) -> bytes`  ← lands the whole slice
- **5a:** fix the mid-refactor `generate_ebook.py` / `set_metadata.py` so a **single-chapter**
  `Story` produces an `.epub` that `epubcheck` passes.
- **5b:** make it **multi-chapter**.
- **5c:** XHTML-sanitize each body (`lxml` + `nh3` per ARCHITECTURE.md); strip images but
  keep their URLs recorded on the `Chapter`.
- **Done when:** = **Verify M0** — `run <AO3 url>` produces an `.epub` that opens in a real
  reader **and** passes `epubcheck`; full chapter count present; images stripped-but-recorded.

### 2.7 Global Definition of Done (every ticket, no exceptions)
A card moves to **Done** only when **all** of these are true:
1. It **matches the ARCHITECTURE.md signature** for the thing it realizes (names and shapes).
2. It has **at least one test that exercises the interface** (smoke or unit), and it's green.
3. It **runs** as far as the slice reaches — no half-wired code left dangling.
4. **No leftover** `TODO` / `pass` / dead branch inside the slice you're calling done.
5. It's **committed** with a message naming the ticket (e.g. `M0/T3: find_toc op + test`).
6. You **ran the check with your own eyes** before moving the card — never on faith.

### Do this first (literally your next move)
1. Create the board file from §4 (2 minutes).
2. Put **M0/T1** in **Doing**. Nothing else goes in Doing.
3. Write T1's one-sentence Done at the top of the card (copy it from above).
4. Start on **Slice 1a**. Don't touch T2 until T1 passes its DoD.

---

## 3. Your weekly cadence

Four touchpoints. Total overhead: well under an hour a week.

- **Monday — Plan (15 min).** Confirm the iteration goal (Iteration 1: *ship M0*). Pull the
  top **1–3 tickets** off the ROADMAP into **This Week**. Write each one's one-sentence Done.
  If you can't write the Done sentence, the ticket's too big — slice it (§1.4) before pulling
  it. Don't pull more than you honestly expect to finish; an over-full week hides slippage.
- **Every working day — Check-in (5 min).** One question: *"What's the single card in Doing,
  and what — if anything — is blocking it?"* Rule: **nothing new enters Doing until the current
  card is Done.** If a card's been in Doing 3+ days, it was too big — slice it in place.
- **The moment a card hits its DoD — Prove it, then move it.** Run the ticket's check (or the
  milestone Verify). *Watch it pass.* Only then drag the card to Done. This "prove it" habit is
  the single highest-leverage thing in this whole document.
- **Friday — Review + Retro (20 min).**
  - **Review (10 min):** if you completed a milestone, run its `Verify M#`. That's your
    demo-to-yourself and the milestone's DoD.
  - **Retro (10 min):** answer three questions in one line each and save them —
    *What went smoothly? Where did I start to get bitten (surprise, rework, bad fit)? What one
    thing do I change next week?* Then apply that one change on Monday.

---

## 4. Your board (todo / doing / done)

Keep it by hand — a markdown file, a whiteboard, or index cards all work equally well. Four
columns. The rule that matters most: **Doing holds at most one card.**

```markdown
# Board — Iteration 1 (week of ____):  Goal = ship M0 (URL → valid .epub)

## Backlog        → see docs/ROADMAP.md (don't recopy it)

## This Week
- [ ] M0/T1  Page/Fetcher seam + static fetch   — Done: fetch(AO3 url) → Page w/ non-empty html
- [ ] M0/T2  Recipe + JSON Store                 — Done: load("archiveofourown.org") → valid Recipe
- [ ] M0/T3  Core ops (metadata/toc/body/next)   — Done: 4 pure ops, each unit-tested on a fixture

## Doing  (MAX 1)
- [ ] M0/T1  ...

## Done  (this iteration)
```

**Board rules:**
- Exactly **one** card in Doing (WIP=1).
- Every card carries its **one-sentence Done**.
- A card reaches **Done** only after you *ran* its check (global DoD §2.7).
- Backlog stays in `ROADMAP.md` — the board just *pulls* from it.

---

## 5. Anti-bite tripwires (read when something feels off)

- **Can't write the ticket's Done as one checkable sentence?** → It's too big. Slice it.
- **Two cards in Doing?** → Stop. Finish one. This is the broad-not-deep pattern re-forming.
- **Thinking "I'll wire it up / test it later"?** → That *is* the 60% bite forming. Land the
  vertical slice now; "later" is where the pieces silently drift apart.
- **Building a layer fully across before anything runs end-to-end?** → You've gone horizontal.
  Get one thin thread green first. (That's the entire point of M0.)
- **Polishing an early ticket — extra sites, extra options, extra nicety?** → Gold-plating.
  Backlog it. The DoD is the ceiling, not the floor; M3–M5 exist so you don't do them now.
- **A card's been in Doing for days?** → It was mis-sized. Slice it *in place* — don't push.
- **Hit a fork that depends on *why* / architecture, not on *how-to-work*?** → **Don't guess.**
  That's Architect territory; the wrong guess here is precisely what detonates at 60%. Route it
  through the orchestrator to the Architect. Two such forks are already open (see below).

**Open forks currently queued for the Architect** (don't guess — noted inline in T3/T4):
1. **T4 navigation scope:** does exercising both the TOC and next-paginated paths in M0 need
   **two** hand-written AO3 recipes (one per navigation shape), or should one AO3 recipe cover
   both? One `Recipe` carries a single `navigation` `Step`, and the per-layout seam is
   explicitly deferred to T13 — so this affects T2's and T4's scope.
2. **Sanitize placement:** does XHTML sanitizing live in `extract_body` (T3) or in
   `build_epub` (T5)? The signatures point both ways (`Chapter.xhtml_body` is *"already
   sanitized"* vs. `build_epub` *"sanitizes each body internally"*).
