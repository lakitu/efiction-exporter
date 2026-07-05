# Make It Loud

*Ten architecture decisions for a scraper that would rather lie than crash.*

You know the failure mode, even if you would rather not. You dive straight into the code, because the code is the fun part. You build the happy path. And somewhere past the halfway mark the design turns on you, and now you are doing archaeology on your own decisions instead of shipping. This document front-loads the architecture instead, because a scraper hides that particular bite until the worst possible moment.

The scariest bug in a scraper is not the one that throws. A crash is honest; it names the line and the file. The bug that actually hurts is the one that succeeds. You point the tool at a 340-chapter story, it runs clean, it writes a valid `.epub`, the file opens in your reader, and chapter 217 turns out to be the site's sidebar. Or the pagination looped and you have the same twelve chapters four times over. Nothing errored anywhere. You find out on a plane, offline, three weeks later.

Call that the plausible lie: output that is wrong but shaped exactly like output that is right. Every decision in this document points at one enemy, the scraper that silently emits plausible garbage and quietly poisons every export that comes after it. Two ideas do most of the work:

1. Make wrong output loud instead of silent.
2. Keep the one unreliable component, an AI, out of the path that runs a thousand times.

Everything else follows from those two.

---

## 1. Treat the AI as a compiler, not an interpreter

The obvious design hands every page to an LLM and asks, "what is the chapter body here?" It demos beautifully, and it is a permanent liability. An interpreter in the hot path is nondeterministic: the same page can come back with a different answer on Tuesday. It costs money and latency on every chapter. And it is untestable, because you cannot write an assertion against a component that is allowed to change its mind.

So invert the arrangement. The AI runs once per domain, studies the site, and emits a reusable Recipe. From then on, ordinary deterministic code replays that Recipe, with no model anywhere near it. That is the line between a compiler, which analyzes once and runs the artifact a million times, and an interpreter, which re-decides on every pass.

The trade-off is real, and worth stating plainly: a compiled Recipe can go stale when a site is redesigned. Decisions 6 and 7 exist precisely to catch that staleness and make noise about it. The bet was never that the site would hold still. The bet is that we will know the moment it stops.

---

## 2. The artifact is a declarative Recipe, not code

So the AI emits an artifact. What the artifact actually is turns out to be the whole question. The tempting answer is to let the model write a little Python extractor for each site, and it is the wrong answer. AI-authored code is unbounded in exactly the dimension you cannot afford. Its failure modes have no floor: a hallucinated `while` that never terminates, an accidentally quadratic parse, a block that is clever and confidently wrong. Accept that design and you ship a new, unreviewed program for every website you support, and you own every bug in all of them.

The artifact is data instead. A declarative Recipe: ordered phases for navigation, body, images, and invariants, each one naming an op from a fixed registry and supplying its parameters.

```python
Recipe(
    domain="archiveofourown.org",
    fetch_mode="static",
    navigation=Step(op="toc", params={"selector": "#chapter_index a"}),
    body=Step(op="extract_body", params={"selector": "div.userstuff"}),
    ...
)
```

Look closely at what the AI actually decides here: which op, and which selector. It chooses from a menu and fills in a few strings. It cannot invent control flow, because there is no control flow to invent. The phases and their order are fixed by us, not by the model.

This is the move that makes the whole thing work. The AI still writes a custom extractor for each site, in the sense that matters, but it writes that extractor as a selection over a fixed vocabulary rather than as arbitrary code. You keep the flexibility and skip the unbounded failure surface. The cost is a ceiling: a Recipe can only express what the registry already knows how to do. Decision 4 is how you raise that ceiling without knocking a hole in the wall.

---

## 3. A fixed registry of ops, and the "enough helpers" bet

Underneath everything is a bet: sites differ on the surface, but a rich enough library of composable helpers handles most of them.

Every archive looks unique and does the same few things underneath. There is a table of contents, or a "next chapter" link to follow. There is a blob of prose sitting in some container. There is a title and an author in some header. Assemble the right dozen or two primitives, `find_toc` and `follow_next` and `extract_body` and `extract_metadata`, and composition covers the long tail. AO3 is `toc + extract_body`. A serialized blog is `follow_next + extract_body`. Same parts, rearranged.

The gap between this and code generation is the entire point of the project. Composition draws from a finite, tested, reviewable set of functions. Code generation draws from the infinite set of strings that happen to parse. You can trust the first one. You can only hope about the second.

---

## 4. When the registry falls short, the AI files a gap report

Sometimes the bet loses. A site navigates in a way that no existing op can express. Now what?

The wrong answer is the one that lets the AI out of its sandbox at the exact moment things get hard: "the registry cannot do this, so write some custom code." That hands the intern the keys precisely when the problem has been confirmed tricky.

The right answer draws a line of ownership. When the registry cannot express a site, the AI emits a gap report, which is a structured request rather than a solution: "I need a capability shaped roughly like this, and it does not exist yet." A human then implements the new op once, with tests, inside the trusted registry, and every future compile is free to compose with it.

The division of labor is the thing to notice. The AI owns selectors and composition, which are common, bounded, low-stakes, and happening constantly. The human owns capability expansion, which is rare, high-stakes, and reaches into the trusted core. The AI does the frequent safe thing and the human does the infrequent dangerous thing, which is the exact inversion of letting a model write code on the fly. This one is deferred for now, but the seam for it is designed in from the start.

---

## 5. Fetch statically first, but hand ops a `Page`, not a string

The proof of concept fetches static HTML with `urllib`, which is the right tool for the first targets. A cliff is visible from here, though. Much of the modern web renders its content with JavaScript, and a static fetch of those pages returns an empty shell. Sooner or later some target will need a real headless browser.

If ops take a raw HTML string, then adding that browser later means rewriting every op. So they do not take a string. They receive a `Page`:

```python
@dataclass(frozen=True)
class Page:
    url: str
    html: str
```

Today a `Page` wraps static HTML. Tomorrow a Playwright-backed `Fetcher` produces a `Page` of the same shape, and not one op has to change. That is a seam: a deliberate joint where one side can be swapped out without disturbing the other. The wrapper looks pointless right now, which is exactly what a good seam looks like before the day you need it. It is insurance, bought while it is still cheap.

One subtlety here is worth spelling out. The real fault line is not static versus headless. It runs between stateless-snapshot ops, which take a page and read it, and stateful-session ops, which click and scroll and wait and only then read. A snapshot is a snapshot no matter who produced it, and the `Page` seam absorbs that difference completely. Interaction, with real session state behind it, is the genuinely different world, and it stays deferred until well past the proof of concept.

The cost of static-first is a blind spot: JavaScript-rendered content is invisible to it. That is acceptable for now. The browser tier is designed for, and deliberately postponed.

---

## 6. Verify before you trust: invariants plus a one-time human look

This is where the plausible lie does the most damage. A fresh Recipe gets promoted, in a single instant, from "the AI's best guess" to "the trusted procedure for every future story on this domain." Get it subtly wrong at that moment and you have not corrupted one export. You have corrupted all of them, silently, for as long as the Recipe lives.

So a new Recipe has to earn trust before it is persisted, and it earns it two ways.

The first is invariants: cheap, mechanical, pure-function assertions that catch the specific ways extraction goes wrong.

```python
def chapter_count_matches_toc(story, params) -> InvariantResult: ...
def min_body_length(story, params)         -> InvariantResult: ...   # a 40-char "chapter" is a lie
def nonempty_title(story, params)          -> InvariantResult: ...
def no_pagination_loop(story, params)      -> InvariantResult: ...   # the same 12 chapters, x4
```

None of these prove the extraction correct. Each one makes a single specific incorrect result impossible to pass off as correct, which is the whole trick of loudness. You cannot cheaply assert the truth, but you can cheaply forbid the known lies.

The second way is the step almost everyone skips: a one-time human confirmation. The compiler shows you the chapter 1 it just extracted and asks whether that is really the story. You answer once, per domain. Machines are good at "the count matches." People are good at "that is the author's note, not the prose." Ten seconds of human attention, spent one time, buys thousands of unattended runs afterward. It is one of the best trades in the whole design.

---

## 7. On every replay, fail loud, and offer to recompile

Compile-time verification catches a Recipe that was born wrong. This decision catches the Recipe that goes wrong later, six months out, when a redesign quietly teaches your once-perfect selectors to grab the wrong `<div>`.

The rule is blunt: every replay re-runs the same invariants, on every run, for every story. When one fails, replay does not shrug and emit a slightly-wrong epub. It halts, it names the specific invariant that failed and shows the evidence, and it offers to recompile. It never ships a broken book quietly.

A failing invariant is expected control flow, not a crash. It is a return value, not an exception:

```python
ReplayResult = Extracted(Story) | Halted(failed_invariant: str, evidence: str)
```

Once this is in place, `last_verified` stops being a decorative timestamp and becomes a last-known-good stamp: the last moment at which reality and the Recipe were confirmed to agree. It is your rot detector. Redesigns are the natural entropy of any scraper, so instead of pretending they will not happen, you wire a smoke alarm to a one-command fix. The same invariant engine that gates the very first compile stands guard over every replay after it. One machine, two jobs.

---

## 8. Content must be valid XHTML, and image URLs get recorded from day one

Two content decisions share one principle: never let wild input become invalid output, and never defer work in a way that forces you to re-analyze the page later.

The web's HTML is feral. Unclosed tags, `<font>` elements surviving from 2004, tag soup that browsers cheerfully forgive. An `.epub` is not a browser. It is strict XHTML inside a zip, and it forgives nothing. Feed it tag soup and the file fails validation and simply will not open. So sanitizing every chapter body into strict, self-contained XHTML, with `lxml` and `nh3`, is not optional. It is the whole difference between "a file" and "a valid epub."

Images are the subtler case. Offline reading is the entire point of the tool, and a book whose illustrations hotlink out to a server that may be unreachable is not really self-contained. So embedding images is a committed feature, not a maybe. Actually downloading and embedding the binaries, though, is work that belongs later in the sequence. The catch that makes "later" safe is this: we record every image URL from day one, right on the `Chapter`.

```python
@dataclass(frozen=True)
class Chapter:
    title: str
    xhtml_body: str                     # already sanitized to valid XHTML
    image_urls: tuple[str, ...] = ()    # recorded in M0, embedded in M4
```

Because the URLs are captured during extraction, turning images on later becomes a pure builder change. Nothing gets re-analyzed, no Recipe gets recompiled, no site gets scraped a second time. You pay the analysis cost exactly once, while you already have the page open in front of you.

---

## 9. A functional core inside a thin seam shell

This is where the reflex question, "OOP or functional?", gets answered by everything above rather than by taste.

The core is pure functions. Ops, invariants, transforms, and the `Recipe`, `Story`, and `Page` data types are all functions over frozen data, with no I/O and no hidden state. The shell is thin and object-shaped: a handful of `Protocol`s placed exactly where the outside world leaks in. The reasons line up with the reliability the earlier decisions bought.

Determinism is what makes the core testable. The reliability loop means nothing unless the same input reliably produces the same output, and pure functions guarantee that where stateful objects do not. Each op gets tested straight through its signature, HTML in and data out, which is what it means to say the interface is the test surface. If you find yourself wanting to test something behind a function's interface, the function is the wrong shape.

Keeping I/O at the edges is the second reason. The network, the disk, the zip, the AI call, all the nondeterministic machinery, lives in the thin shell. That leaves roughly ninety percent of the code trivially testable, and keeps the awkward ten percent small and cornered where you can see it.

And data plus pure functions simply is this design. "The AI emits data; the code replays data" does not want objects that carry behavior around with them. It wants functions over data. The paradigm here is not a preference; it is the same idea the rest of the document keeps making, wearing different clothes.

So where do the objects go? Only at real seams. And there is a concrete test for "real": a seam earns a `Protocol` when two or more implementations actually vary across it. `Fetcher` has a static version now and a browser version later. `Store` is a JSON file now and a database later. `LlmClient` is the real API in production and a fake in tests. Two adapters each, so all three are real seams.

Ops and invariants, by contrast, are all one shape. Picture a class hierarchy sitting on top of them, then run the deletion test: delete the base class and ask whether the complexity comes back. It does not, because the hierarchy was never doing any work. It fails the test and never gets built. The discipline fits in one sentence: spend interface complexity only where behavior actually varies. Everywhere else, a plain function in a `dict` registry is enough.

One last property is worth naming. `replay`, `compile_recipe`, and `build_epub` are deep functions: a one-line signature stretched over a great deal of hidden behavior. A narrow interface over a deep implementation is the good kind of module. You get all the leverage of the implementation through a tiny surface, and when something breaks, all the bugs are waiting in one findable place.

---

## 10. The compiler's bounded fetch-and-decide loop

The best paradox comes last. To fetch the right pages, the table of contents and one representative chapter, you would already need to understand how the site is structured. But understanding the structure is the compiler's entire job. That is a real chicken-and-egg, not a rhetorical one.

You could resolve it by letting the AI simply browse: hand it a fetch tool and let it wander the site on its own. That drags an unbounded, nondeterministic agent, the exact thing decision 1 threw out, straight back in through the compile-time door.

The actual resolution is the same discipline as the Recipe, applied one level up. The AI decides which links are worth following, and your code does the following. It runs as a bounded loop:

```
fetch(entry_url) -> prune to a link-skeleton (drop prose, keep structure + link text)
repeat up to 2 or 3 rounds:
    ask(pages_seen) -> FollowLinks(urls, reason) | EmitRecipe(recipe) | GapReport(...)
        FollowLinks -> YOUR code fetches, rate-limited and cached, then loops
        EmitRecipe  -> break
```

Each round, the AI hands back one small tagged union: follow these links, here is the recipe, or I need a capability that does not exist. Never a free-form action, always a choice from a fixed menu of structured options, the same way the ops registry works. Your deterministic code performs all of the actual I/O, and the loop is capped at a couple of rounds so it cannot spiral.

One point gets misread often enough to state carefully. "Compiler, not interpreter" bounds the output, a static Recipe, and says nothing about how sophisticated the compiler is on the inside. The compile step is allowed to be smart, iterative, and multi-round. What it is not allowed to do is emit anything other than inert, verified data. The rule holds everywhere in the system: the AI emits structured data, and deterministic code executes it. You have now seen that rule at replay time, and again at compile time. It goes all the way down.

---

## What this architecture gives up

No honest design document skips the bill, so here it is.

- **Bounded expressiveness.** A Recipe can only say what the op registry knows how to say. A genuinely novel site is blocked until a human adds an op, which is slower than "let the AI write whatever code it wants," on purpose. We traded ceiling for floor.
- **Static-first blind spots.** JavaScript-rendered sites are invisible to the proof of concept. The `Page` seam is shaped so the browser tier drops in cleanly later, but until that tier exists, those sites do not work.
- **One-time human friction.** Every new domain costs one manual "yes, that is chapter 1." Fully unattended onboarding would be nicer, but ten seconds is a cheap premium against silently corrupting a whole domain forever.
- **Per-domain, not per-layout, granularity.** One Recipe per domain, for now. A site that serves two different layouts will eventually need per-layout recipes and a detector to choose between them. The `Store` is shaped to allow that, but we do not build the multi-layout machine before we have the second layout.

Every one of these has the same shape. We gave up reach to buy trust. That is the trade this entire document keeps making, deliberately, over and over.

---

## The one lesson to carry to the next project

Strip away the epubs and the selectors and the fanfiction, and a single transferable idea is left. Take it with you to whatever you build next.

Keep unreliable components out of your deterministic path by making them emit verified data instead of behavior.

An AI, a flaky third-party API, anything you cannot fully trust: do not wire it inline where it runs on every request and re-decides every time. Push it out to the edge, run it once, and have it produce data you can validate, version, cache, and replay. Then let boring, testable, deterministic code handle the part that has to be right a thousand times in a row.

The AI writes the Recipe once. Your code, the code you can actually sit down and reason about, runs it forever after. That is how you make the plausible lie impossible: you never let the thing that might lie sit next to the thing that has to be trusted. And on the day something slips through anyway, an invariant is already standing there, ready to make it loud.
