# eFiction Exporter — Build Roadmap

> A plain checklist to build against, in dependency order. Each ticket names the interface it
> realizes — see [`ARCHITECTURE.md`](./ARCHITECTURE.md) for the signatures and the *why*.

**Sequencing rule:** build the deterministic replay + invariant harness *before* the AI, so
you have a known-good pipeline to **grade the AI's output** against. Build the grader before
the thing it grades.

---

## M0 — Walking skeleton (no AI): URL → hand-written recipe → valid `.epub`

Goal: prove the whole deterministic pipeline on one site (AO3) with a *hand-written* recipe.

- [ ] **T1 — `Page`/`Fetcher` Protocol + static impl.** Port `extract_fields.py`'s urllib
      fetch behind it. Ops take `Page`, not `str`. *(The one seam that's expensive to retrofit — do it first.)*
- [ ] **T2 — `Recipe` dataclass + JSON load/validate (`Store`).** Migrate the existing AO3
      entry in `website_formats.json` into a hand-written recipe.
- [ ] **T3 — Core ops** (pure funcs + registry): `extract_metadata`, `find_toc`,
      `extract_body`, `follow_next`.
- [ ] **T4 — `replay(...)` → `Story`.** Handles AO3's TOC *and* next-paginated works. Executor
      owns the fetch loop; ops stay pure.
- [ ] **T5 — `build_epub(story)` → valid multi-chapter `.epub`.** XHTML sanitize each body;
      fix the mid-refactor `generate_ebook.py` / `set_metadata.py`.

**Verify M0:** `run <AO3 url>` opens in a reader **and** `epubcheck` passes; full chapter
count present; images stripped-but-recorded.

---

## M1 — Reliability spine

- [ ] **T6 — Invariant registry** (pure funcs): `min_body_length`, `chapter_count_matches_toc`,
      `nonempty(title/author)`, `no_nav_chrome`, `no_pagination_loop` (+ hard max-chapter cap).
- [ ] **T7 — Wire invariants into `replay`.** Return `Halted(failed, evidence)` on failure;
      stamp `last_verified` on success.

**Verify M1:** deliberately break a selector in the AO3 recipe → `replay` returns `Halted`
naming the invariant; **no** epub is written.

---

## M2 — The AI compiler (`learn_website` grown up)

- [ ] **T8 — `LlmClient` seam + structured output.** The per-round union
      `FollowLinks | EmitRecipe | GapReport`. *(Use the `claude-api` reference for model id + structured output.)*
- [ ] **T9 — `compile_recipe(...)`** bounded fetch/decide loop + self-check + human confirm;
      persist via `Store`. Fix the current bug where `learn_website`'s result is discarded.
- [ ] **T10 — CLI miss-path:** unknown domain → compile → confirm → save → replay.

**Verify M2:** a brand-new static site (e.g. Royal Road) compiles a working recipe; you
confirm chapter 1; a **second** story from that domain makes **zero** AI calls (assert it).

---

## M3 — Breadth & robustness ("most sites" becomes real)

- [ ] **T11 — Politeness:** rate-limit/backoff, robots, proper AO3 adult-interstitial handling.
- [ ] **T12 — Partial-fetch resume** for long works (don't lose 40 chapters to one 503).
- [ ] **T13 — Per-layout seam** in `Store` (design it; don't build multi yet).
- [ ] **T14 — Gap-report scaffolding** (emit a structured request instead of a bad recipe).
- [ ] Add 2–3 real sites to prove generality.

---

## M4 — Images (committed feature)

Depends only on M0 (URL recording) + M1 (builder) — **resequenceable earlier** if you want a
"complete" product sooner.

- [ ] **T15 — Download + embed in-content images;** rewrite `src` to local path;
      broken/hotlink-protected → skip + placeholder; resize/cap.
- [ ] **T16 — Cover image + richer metadata** (summary, tags, series).

**Verify M4:** an illustrated work opens offline with images visible; `epubcheck` still passes.

---

## M5 — Future tiers (defer until a target demands it)

- [ ] **T17 — Playwright `Fetcher`** (render-only tier); auto-detect "content missing from
      static HTML" → `fetch_mode = browser`.
- [ ] **T18 — Interaction ops** (`click`/`scroll`/`wait`) — gap-report-driven only.
- [ ] **T19 — Web service:** wrap executor/compiler in an API; `Store` → DB; async compile jobs.
