# eFiction Exporter — Architecture

> Your **at-the-fork reference** while building. It records the load-bearing decisions, the
> code shape (paradigm + signatures), where the seams go, and how to decide when to split a
> helper. Companion docs: [`ROADMAP.md`](./ROADMAP.md) (build order) and
> [`architecture-decisions.md`](./architecture-decisions.md) (the *why*, in depth).

---

## Context

A local tool (later, maybe a website) that exports online fiction into **valid,
self-contained `.epub`** files for offline reading. Core bet: *sites differ, but a
rich-enough library of composable extraction helpers handles most of them.*

The failure mode the entire design exists to defeat: a scraper that **silently** emits
plausible-looking garbage and poisons every future export.

Organizing decision: **the AI is a _compiler_, not an _interpreter_.** It runs **once per
domain**, emits a reusable, human-editable **Recipe** (data, not code); deterministic code
replays that Recipe forever. The AI is never in the replay hot path.

---

## The ten decisions

| # | Decision | Choice |
|---|----------|--------|
| 1 | Scope | Curated class now (fanfiction archives), *any* fiction site eventually. "Enough helpers → most sites." |
| 2 | AI role | **Compiler** — runs once per domain, emits a reusable artifact. |
| 3 | Artifact | **Declarative Recipe** — ordered ops from a *fixed registry* + params. Data, not code. |
| 4 | Missing capability | AI emits a **gap report** (requests an op); a human adds it. Never AI-authored code. *(deferred)* |
| 5 | Fetch | **Static-first** + **browser seam**. Ops receive a **`Page`, not a raw HTML string.** |
| 6 | Trust-before-use | Compiler self-checks via **invariants** + **one-time human confirm** before persisting. |
| 7 | Replay guard | Every replay re-runs invariants; on failure **halt + offer recompile**. `last_verified` = last-known-good. |
| 8 | Content | Sanitize→valid-XHTML is **mandatory**. Images: **record URLs now, embed later** (committed feature). |
| 9 | Coding paradigm | **Functional core + seam shell.** Pure funcs for ops/invariants/transforms; Protocols only at real seams. |
| 10 | Compiler perception | **Bounded fetch/decide loop.** AI directs which links to fetch; your code fetches (capped rounds). |

---

## The reliability loop (why this design is trustworthy)

```
compile once  →  prove before trust (invariants + human confirm)  →  persist recipe
      ↑                                                                    ↓
  recompile  ← halt + report failed invariant  ←  self-check every replay  ← deterministic replay
```

No garbage epub is ever emitted silently. Rot (a site redesign) is caught by the *same*
invariant engine that gates the first compile. Recovery is one command.

---

## Coding paradigm — functional core, seam shell

Pure functions for the **core** (ops, invariants, transforms, data); light OOP (`Protocol`)
only at the **real seams** (`Fetcher/Page`, `Store`, `LlmClient`); orchestrators are **deep
plain functions** that accept their dependencies.

Why this is the cheapest path to the reliability above:

1. **Determinism = testability.** The reliability loop only *means* something if
   *same input → same output*. Pure functions guarantee it; stateful objects don't. Each op
   is tested straight through its signature — *the interface is the test surface*.
2. **Quarantine I/O.** Network, disk, the AI call, the zip are nondeterministic — push them
   into the thin shell (`Fetcher`/`Store`). ~90% of the code (the core) becomes trivially
   testable; the untestable 10% stays small and isolated.
3. **Seams only where behaviour varies.** `Fetcher/Page`, `Store`, `LlmClient` each have two
   real adapters (real one now, fake/alternate later) → a Protocol earns its keep. Ops and
   invariants have *one* shape → a class hierarchy there **fails the deletion test** (delete
   the base class, no complexity reappears — it was ceremony).
4. **Data + pure functions IS the design.** "AI emits a Recipe (data); code replays it."
   Objects-with-behaviour fight that split; pure functions over data *are* it.

### Where the seams are — and aren't (apply the deletion test)

| Thing | Seam? | Shape |
|-------|-------|-------|
| `Fetcher` / `Page` | **Real** (static now, headless browser later) | `Protocol` |
| `Store` (recipes) | **Real** (JSON file now, DB later) | `Protocol` |
| `LlmClient` | **Real** (real API now, fake in tests) | `Protocol` |
| Ops (`extract_body`, `find_toc`, …) | No — all one shape | pure funcs in a `dict` registry |
| Invariants | No — all one shape | pure funcs in a `dict` registry |
| Executor / Compiler / EPUB builder | No — one implementation each | deep plain functions |

---

## Core interfaces (the signatures to build against)

```python
# ---------- data: functional core, frozen dataclasses ----------
FetchMode = Literal["static", "browser"]

@dataclass(frozen=True)
class Page:                      # what ops receive — NOT a raw str (this is the headless seam)
    url: str
    html: str

@dataclass(frozen=True)
class Metadata:
    title: str; author: str; date: str; publisher: str; summary: str = ""

@dataclass(frozen=True)
class Chapter:
    title: str
    xhtml_body: str             # already sanitized to valid XHTML
    image_urls: tuple[str, ...] = ()   # recorded now (M0), embedded later (M4)

@dataclass(frozen=True)
class Story:
    metadata: Metadata
    chapters: tuple[Chapter, ...]

@dataclass(frozen=True)
class Step:                      # one phase of a recipe = an op name + its params
    op: str
    params: dict[str, object]

@dataclass(frozen=True)
class Recipe:                    # the compiled artifact; phase-structured, versioned
    schema_version: int
    domain: str
    fetch_mode: FetchMode
    metadata: dict[str, str]                 # field -> selector
    navigation: Step                         # op in {toc, next, single} + params
    body: Step                               # e.g. extract_body + selector
    images: Step                             # record_urls now; download_embed later
    invariants: tuple[Step, ...]
    provenance: dict[str, object]            # derived_from, compiled_at, last_verified, model

# ---------- seams: the only real OOP (Protocols) ----------
class Fetcher(Protocol):
    def fetch(self, url: str, mode: FetchMode = "static") -> Page: ...

class Store(Protocol):
    def load(self, domain: str) -> Recipe | None: ...
    def save(self, domain: str, recipe: Recipe) -> None: ...

class LlmClient(Protocol):
    def ask(self, prompt: str, schema: type) -> object: ...   # structured output

# ---------- registries: pure functions, not classes ----------
# Ops are PURE: HTML(+params) in, data out. They never fetch — the executor owns the
# fetch loop and calls ops between fetches. That keeps every op a trivial unit test.
#   find_toc(page, params)     -> list[str]        (chapter URLs)
#   follow_next(page, params)  -> str | None       (next URL, or None to stop)
#   extract_body(page, params) -> str              (sanitized XHTML)
#   extract_metadata(page, params) -> Metadata
Op        = Callable[[Page, dict], object]
Invariant = Callable[[Story, dict], "InvariantResult"]
OpRegistry        = dict[str, Op]
InvariantRegistry = dict[str, Invariant]

# ---------- orchestrators: deep functions, inject deps, return results ----------
# ReplayResult  = Extracted(Story) | Halted(failed_invariant: str, evidence: str)
def replay(recipe: Recipe, entry_url: str, *,
           fetch: Fetcher, ops: OpRegistry, invariants: InvariantRegistry) -> "ReplayResult": ...

# CompileResult = Compiled(Recipe, evidence) | Gap(GapReport)
def compile_recipe(entry_url: str, *,
                   fetch: Fetcher, ask: LlmClient, ops: OpRegistry, invariants: InvariantRegistry,
                   max_rounds: int = 2, max_fetches_per_round: int = 5) -> "CompileResult": ...

def build_epub(story: Story) -> bytes: ...       # sanitizes each body to valid XHTML internally
```

Notice how **deep** the three orchestrators are: `replay`, `compile_recipe`, and
`build_epub` each hide a large amount of behaviour behind a one-line interface. That depth is
what gives you leverage (one implementation, many call sites and tests) and locality (bugs
concentrate in one place).

---

## The compile loop (inside `compile_recipe`)

The chicken-and-egg: to fetch the *right* pages you'd need to already understand the site —
but that's the compiler's job. Resolution: **the AI decides which links to follow; your code
does the fetching.** A bounded loop:

```
fetch(entry_url) -> prune to a link-skeleton (drop prose, keep structure + link texts)
repeat up to max_rounds:
    ask(pages_seen) -> one of:
        FollowLinks(urls<=K, reason)  -> YOUR code fetches + prunes + appends
                                         (deterministic, rate-limited, cached)
        EmitRecipe(recipe)            -> break
        GapReport(...)                -> return Gap
verify-before-trust: replay(recipe) on the sample, run invariants, show chapter 1 for y/n
-> Compiled | Gap
```

The AI **directs**, your code **fetches** — the *same* "AI emits structured data, deterministic
code executes it" discipline as the Recipe itself, applied at compile time. Bounded by the
round/fetch caps, testable via injected fakes, cheap because skeletons are tiny.

The AI's per-round reply is a small tagged union — `FollowLinks | EmitRecipe | GapReport` —
never free-form actions. "Compiler, not interpreter" constrains the *output* (a static
recipe); it does **not** limit how sophisticated the compiler is internally.

---

## Split heuristics (the during-build judgment calls)

- **Deletion test.** Would deleting this helper make complexity *vanish* (→ pass-through;
  inline it) or *reappear across callers* (→ it earns its keep)?
- **Depth check.** Interface much smaller than the body → deep (good). Interface nearly as
  big as the body → shallow; hide more or don't split.
- **Two-adapters rule.** Add a Protocol/seam only when **≥2 things actually vary** across it.
  One adapter = a hypothetical seam; don't abstract yet.
- **Interface = test surface.** If you want to test *past* a helper's interface, it's the
  wrong shape — reshape until the thing you want to test *is* the interface.
- **Split an op** when its parts vary independently across sites (find-links vs follow-next).
  **Keep it whole** when its parts always change together.
- **Core signature shape:** `(inputs, *, injected_deps) -> result`. No hidden state, no I/O
  in the core, return data (don't mutate args).

---

## Smaller recommendations (change any you disagree with)

- **Recipe = phase-structured**, not a general pipeline DSL. Fixed phases (navigation / body
  / images), each an op + params. A general nested pipeline stays deferred behind gap reports.
- **Granularity: per-domain now**, with `Store` shaped so a domain *could* map to multiple
  recipes + a detector (per-layout) later. Don't build multi yet.
- **Error handling:** expected outcomes are **return values** (`ReplayResult`,
  `CompileResult` tagged unions) — an invariant failure is control flow, not a bug. Reserve
  **exceptions** for genuinely exceptional I/O, caught at the shell.
- **Validate at trust boundaries:** plain dataclasses internally; use **pydantic (or
  jsonschema)** at the two *untrusted* edges — the AI's emitted recipe JSON, and recipes
  loaded from disk. Everywhere else, dataclasses.
- **Sync for the POC.** The functional core is I/O-free, so async is a shell-only concern you
  can add later without touching the core.
- **Non-negotiable build requirements:** XHTML sanitize (`lxml` + `nh3`); politeness
  (rate-limit/backoff, robots, retire the `?view_adult=true` hack).

---

## Reuse map (existing code → new home)

| Existing | Becomes |
|----------|---------|
| `exporter/extract_fields.py` | split → `fetch/` (Page/Fetcher), `ops/`, `store/`, `executor/` |
| `exporter/learn_website.py` (stub) | `compiler/` (bounded fetch/decide loop) |
| `exporter/generate_ebook.py` + `set_metadata.py` + `templates/` | `epub/` (fix mid-refactor; multi-chapter) |
| `exporter/website_formats.json` (AO3 entry) | recipe store; the AO3 entry **seeds the M0 hand-written recipe** |
| `exporter/templates/website_format.json` | superseded by the `Recipe` schema |

Suggested package layout:

```
exporter/
  fetch/       Page + Fetcher (Protocol). Static impl now; Playwright later.
  ops/         The registry of pure extraction functions.
  recipe/      Recipe dataclass, (de)serialization, schema versioning.
  invariants/  Pure assertion functions. Imported by BOTH executor and compiler.
  executor/    replay(): interprets a Recipe, owns the fetch loop, runs invariants.
  compiler/    compile_recipe(): the bounded fetch/decide loop + self-check.
  epub/         build_epub(): Story -> valid .epub. (templates/ live here.)
  store/       Recipe persistence (JSON file now).
  cli.py       Entry point.
```
