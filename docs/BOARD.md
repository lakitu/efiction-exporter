# Board — eFiction Exporter

> **The live state of the work.** This is the one file to look at daily and the first file the
> Scrum Master reads to pick back up. Method lives in [`WAYS-OF-WORKING.md`](./WAYS-OF-WORKING.md);
> backlog lives in [`ROADMAP.md`](./ROADMAP.md). Two rules that matter most:
> **Doing holds at most one card (WIP=1)**, and **a card reaches Done only after you *ran* its
> check with your own eyes.**

---

## Iteration 1 — week of 2026-07-05  ·  Goal = ship **M0** (AO3 URL → valid `.epub`, no AI)

**Say the goal out loud:** *An AO3 URL goes in; a valid, readable `.epub` comes out — no AI,
one hand-written recipe.*
**Iteration demo (the DoD for the whole milestone) = ROADMAP's "Verify M0":** `run <AO3 url>`
opens in a reader **and** `epubcheck` passes; full chapter count present; images
stripped-but-recorded.

---

## Backlog
→ see [`docs/ROADMAP.md`](./ROADMAP.md) (M0→M5 / T1→T19, dependency-sorted). **Don't recopy it —
this board just *pulls* the next 1–3 cards from it.**

## This Week  (pulled from the backlog, in dependency order)
- [ ] **M0/T1** — Page/Fetcher seam + static fetch — *Done:* `fetch(<AO3 chapter url>)` returns a `Page` with non-empty `.html`, proven by one smoke test; ops receive a `Page`, never a raw `str`.
- [ ] **M0/T2** — Recipe + JSON Store — *Done:* `Store.load("archiveofourown.org")` returns a valid `Recipe` from disk, and a deliberately-broken recipe file is rejected with a clear error.
- [ ] **M0/T3** — Core ops (metadata/toc/body/next) — *Done:* four **pure** ops, each registered and unit-tested against a saved-page fixture (no network in tests); test run green.

## Doing  (MAX 1)
- [ ] **M0/T1** — Page/Fetcher seam + static fetch
      - *Done sentence:* `fetch(<AO3 chapter url>)` returns a `Page` with non-empty `.html` (one smoke test); ops take a `Page`, not a `str`.
      - *Why first:* it's the one seam that's expensive to retrofit — the headless-browser joint. Get it wrong later and every op changes.
      - *Slices (day-sized):* **1a** define `Page` (frozen: `url`, `html`) + `Fetcher` Protocol (`fetch(url, mode="static") -> Page`), matching ARCHITECTURE.md · **1b** one static `Fetcher` wrapping the existing urllib fetch from `extract_fields.py` behind `.fetch()`.

## Done  (this iteration)
_(nothing yet — first card lands here when T1 passes its DoD)_

---

## Global Definition of Done  (every card, no exceptions — from WAYS §2.7)
A card moves to **Done** only when **all** are true:
1. Matches the **ARCHITECTURE.md signature** for the thing it realizes (names + shapes).
2. Has **≥1 test that exercises the interface** (smoke or unit), and it's green.
3. **Runs** as far as the slice reaches — nothing half-wired left dangling.
4. **No leftover** `TODO` / `pass` / dead branch inside the slice you're calling done.
5. **Committed** with a message naming the ticket (e.g. `M0/T3: find_toc op + test`).
6. You **ran the check with your own eyes** before moving the card — never on faith.

## Anti-bite tripwires  (glance here when something feels off — full list: WAYS §5)
- Can't write the card's Done as one checkable sentence? → too big, slice it.
- Two cards in Doing? → stop, finish one. That's the broad-not-deep pattern re-forming.
- Thinking "I'll wire it up / test it later"? → that *is* the 60% bite forming. Land the slice now.
- Building a layer fully across before anything runs end-to-end? → you've gone horizontal. Get one thin thread green.
- Fork depends on *architecture* not *how-to-work*? → **don't guess.** Route it to the Architect (two forks already open — see below).

---

## Log  (append one dated line per touchpoint — this is the memory the Scrum Master resumes from)

- **2026-07-05 — Iteration 1 opened.** Goal set: ship M0. Pulled T1→T2→T3 into This Week.
  **M0/T1 placed in Doing** (WIP=1). Board + scrum-master handoff created. Two architecture
  forks logged for later (T4 nav scope; sanitize placement). **Next move:** start Slice 1a —
  define `Page` + the `Fetcher` Protocol. Nothing else enters Doing until T1 passes its DoD.

## Retro  (Fridays, 10 min — three lines, then apply the one change on Monday)
_(first retro at the end of week of 2026-07-05: What went smoothly? Where did the bite start? One change next week?)_
