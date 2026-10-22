<!-- lit-scan | sanitised from a private skill. Paths, addresses and personal configuration have been replaced with placeholders; you will need to point it at your own. -->

# /lit-scan — Weekly Qualitative-Research Newsletter

A personal weekly qualitative-research newsletter. It reads across your whole patch for you and boils it down to ONE email — you subscribe to nothing. Three substantive strands: (1) qualitative research methods and craft (the feed for her methods paper), (2) your field — ethnography of crime and violence, and the political economy of organized crime, and (3) a small standing thread on AI in qualitative methods. Sources: OOIR's trending sociology and political-science feeds, her journals (via Crossref), engaging discourse sources (Give Methods a Chance / The Society Pages, Contexts, Broadstreet, Temple of Sociology), and live X (Grok CLI) + Bluesky. Auto-**sends** a Gmail digest to you (cc Megan Kang) — it should arrive without her doing anything.

The design goal is one readable digest, not six inboxes: the scan does the reading of every source and synthesizes. Favor the readable and argument-driven (an interview about how a study was done, an essay, a live debate, an exemplary study) over dry technique papers — you has said the boring methods papers go unread.

Sibling: **`/ai-tools-scan`** is the other scan — practical AI tools, the Claude Code ecosystem, and the SDK (using AI well). Anything that is really an AI-tool or "using AI well" item belongs there, not here; the two dedupe against each other.

**Self-developing.** Beyond a fixed follow-list, the scan topic-searches X and Bluesky each run for new voices across your patch, auto-adds high-signal ones to `sources.yaml`, and retires handles that go quiet. It should not need you to maintain it.

Source of truth: `~/lit-scan/`
Invoked via symlink at `~/.claude/commands/lit-scan.md`. All state lives in the yaml files.

## Usage

```
/lit-scan              # Full Monday scan — drafts email, updates seen.json
/lit-scan --dry-run    # Fetch and score but skip email draft and seen.json write
```

## Design rules (DO NOT VIOLATE)

1. **Only-emit-if-fetched, and a failure is a failure.** Every URL in the email or scan log must have come back from a real fetch in this run — the `lit_scan_fetch.py` helper, a WebFetch that returned content, or a Grok call that returned a post URL. No URL hallucination. No URL construction from memory or from search-result snippets.

   **A failed fetch is recorded as a failure. It is never written to `seen.json`, never counted, and never described as if it had succeeded.** On 2026-06-23 a run wrote three items into `seen.json` with `url: pending_phase_3_verification` and reported them as included — inventing papers rather than reporting that the fetch had broken. If a source fails, the correct output is a `WARN` line in the scan log, a named failure in the email's run-notes, and nothing else. A thin week reported honestly is a good week. A padded week is a broken scan.
2. **No time cutoff.** If research across any field is actively being discussed or published about using AI in their methods, include it. No 7-day or 30-day window.
3. **Load voice profile before drafting the email.** Phase 6 reads `~/.claude/voice/WRITING_VOICE.md` before writing. Professional register. No consultant scaffolding.
4. **Broad relevance.** Include research from any discipline (sociology, economics, biology, engineering, etc.) that shows how practitioners are using AI in their research. No domain filter.
5. **Priority boosts come from the configs.** Topics with a `priority_boost` and workstreams `flagged_by: owner` raise an item's score and sort it above same-score items. See `topics.yaml` and `team_priorities.yaml`.
6. **Never auto-save reference files.** The scan proposes target paths in `<knowledge-base>/<topic>/reference/` but does not write them. The owner reviews the scan log and creates reference files manually.
7. **Never auto-merge known_tools additions.** The scan writes a suggestions file at `scans/known_tools_additions_YYYY-MM-DD.yaml`. The owner reviews and merges approved entries into `known_tools.yaml` by hand.
8. **X and Bluesky are scanned live, not punted to a manual list.** Both get a per-handle pull AND topic-wide discovery: X via the Grok CLI (1.7a/1.7b), Bluesky via its public read API (1.7c/1.7d). See Phase 1.7. The scan self-develops **both** follow-lists (Phase 3.6 + 5e): it may add and retire X and Bluesky handles in `sources.yaml` on its own, logging every change.
9. **Relevance screen, not an adoption filter (Phase 4d).** Apply `candidate_profile.md`, which now screens out ONLY genuine engineering/industry noise (kernel perf, training internals, governance, pure benchmarks). It does NOT screen on whether something is usable today. New, not-yet-adoptable tools and concepts are the point — keep them. When in doubt, keep the item.
10. **Bookkeeping — no permission prompts (so this runs unattended).** Shell pipes (`cat file | python3 …`), heredocs, `for` loops, and command substitution (`X=$(… | …)`) are what make an unattended run stop for a Bash approval. `WebFetch` is already allowed unconditionally in user settings, so fetching is never the problem — shell shape is.

    Every step therefore has a single-command form, and you use it:
    - **Fetching** → `python3 ~/.claude/scripts/lit_scan_fetch.py all --out <dir>` (Phase 1a)
    - **Dedupe / seen.json** → `python3 ~/.claude/scripts/scan_seen.py <cmd> …` (Phase 4b, 5b)
    - **Reading results, writing logs** → Read / Write / Edit tools
    - **X** → the Grok wrapper, batched three handles at a time

    If you find yourself about to write a pipeline, the route belongs in a script instead. Add it there, once.

---

## Phase 0 — Load context

Read the following. Abort if any required file is missing.

1. `topics.yaml` — two-track topics mapped to knowledge-base folders with search terms, anchor authors, and `priority_boost`.
2. `sources.yaml` — tiered sources + the live `x_handles` / `bluesky_handles` / `discovery` blocks.
3. `team_priorities.yaml` — your workstreams in priority order (filename kept for compatibility).
4. `candidate_profile.md` — the relevance screen for Phase 4d (noise-only; no adoption test).
5. `known_tools.yaml` — tools already known, for novelty detection.
6. `seen.json` — dedupe cache. If missing, initialize as `{}`.
7. `~/.claude/voice/WRITING_VOICE.md` — loaded here so Phase 6 has it ready.

Also confirm the **Grok CLI** is usable for the live X pass (Phase 1.7): run `~/.config/grok/run-grok.sh --help`. That wrapper sets PATH and sources the API key internally, so every Grok call is ONE allowlisted command instead of a chained `export …; source …; grok …` line (which unattended scheduled runs won't auto-approve, stalling the run). If Grok is unavailable, run everything else and note in the email that the X pass was skipped (do NOT fall back to a manual checklist).

And confirm the **Bluesky credential** for the discovery pass (Phase 1.7d): `source ~/.config/bsky/env` and check `$BSKY_HANDLE` and `$BSKY_APP_PASSWORD` are non-empty. If absent, run everything else (including the public per-handle Bluesky read in 1.7c) and note that Bluesky topic-discovery was skipped.

**Abort conditions:** topics.yaml, sources.yaml, or team_priorities.yaml missing → stop and stop and ask the owner to restore them from the knowledge-base folder.

**No time window.** Items are included regardless of publication date if they are actively being discussed or studied. Phase 2 filters only for language and missing URLs.

---

## Phase 1 — Fetch

### 1a — The API passes: ONE command, no improvising

Run the helper. It fetches arXiv, SocArXiv, all six Tier C journals, and both Bluesky passes, and writes one JSON file per pass plus a `fetch_report.json`:

```bash
python3 ~/.claude/scripts/lit_scan_fetch.py all --out <scratch_dir> --since-days 45
```

Then Read the JSON files. Postings arrive already in the Phase 2 shape.

**Do not invent a fetch route.** If a pass fails, its status in `fetch_report.json` says so and you report that failure — you do not go hunting for a workaround mid-run and you do not fill the gap from memory. If a route needs to change, the script changes, once, and every future run inherits it.

**Why a script and not WebFetch instructions.** The three original strategies (`arxiv_search`, `osf_search`, `journal_search`) were described as scoped Google queries. None of them work: Google blocks WebFetch, `journals.sagepub.com` returns 403, and `osf.io` preprint pages are JavaScript shells that return the word "OSF". Every run improvised a different route, coverage swung week to week, and the six Tier C journals — the core of this scan — returned nothing at all from Apr to Jul 2026. The tested routes now live in the script:

| Pass | Route | Note |
|---|---|---|
| `arxiv` | `export.arxiv.org/api/query` Atom API | never the website, never Google |
| `osf` | `api.osf.io/v2/preprints/` JSON | preprint *pages* are JS shells |
| `journals` | `api.crossref.org/journals/<issn>/works` | ISSNs in `sources.yaml`, verified Jul 21 2026 |
| `bsky-handles` | `public.api.bsky.app` getAuthorFeed | no auth needed |
| `bsky-discovery` | `bsky.social` searchPosts | auth required; unauth returns 403 |

The script writes `fetch_report.json` with per-pass `status` (`ok` / `empty` / `degraded` / `failed`), item counts, and the exact error text. **Copy that report verbatim into the scan log and summarize it in the email's run-notes.** It is the run's honesty record.

### 1b — `substack_rss` (still WebFetch)

Fetch `https://<domain>/feed` with WebFetch prompt:
> List every post in this RSS feed. For each: exact title, publication date in ISO format, direct URL, author, and the first 2-3 sentences of content. Return as JSON-like list.

**Why RSS not homepage:** Substack homepages are JavaScript-rendered and return only the header to WebFetch. The `/feed` endpoint returns static XML that renders cleanly.

### 1c — `static_html` (still WebFetch)

Fetch `<domain>` or the configured `index_url`. WebFetch prompt:
> List the 8 most recent posts on this site. For each: exact title, date, URL, 2-sentence content summary.

### 1d — Trending-paper aggregators: Semantic Scholar (replaces OOIR)

**OOIR is blocked as of 2026-09-22** (Cloudflare Bot Management on ooir.org; HTTP 403 on all requests including browser User-Agents). Both OOIR entries in `sources.yaml` carry `status: blocked`. Do not attempt to WebFetch them — it will fail.

The `trending` pass in `lit_scan_fetch.py` is the replacement. It was added to the script Sep 22, 2026 and is included automatically in the `all` command run in Phase 1a. It queries Semantic Scholar for recently-published papers in the scan's subject areas. Read `trending.json` from the scratch dir alongside the other pass outputs.

**Key difference from OOIR**: OOIR showed "most shared on social media." Semantic Scholar shows "recently published matching these queries." The social-media trending signal is partially covered by the X and Bluesky passes. Note this distinction in the scan log and email run-notes when referencing field-currents papers that came from the trending pass.

Only-emit-if-fetched still holds: if the trending pass fails (check `fetch_report.json`), log `WARN: trending pass failed` and continue — never reconstruct papers from memory.

---

## Phase 1.7 — Live social (X via Grok, Bluesky via public API)

This replaces the old manual X/LinkedIn checklist. Three passes, all producing postings in the Phase 2 shape (`source_tier: "X"` or `"BSKY"`, `author` = handle).

### 1.7a — X per-handle pull (Grok) — BATCH IN THREES

**Batch size 3, timeout 240s.** A single call carrying all 9-11 handles times out: it did so twice at 600s on 2026-07-21 and returned nothing, losing the whole per-handle pass. Grok runs one `search_x` per handle internally, so cost is linear and the call dies on the tail. Split `x_handles.track_b` (plus `discovered_voices`) into groups of three and make one call per group. If a group times out, retry that group once, then log `WARN: X per-handle group N timed out` and continue — the other groups still land.

Per group, via the wrapper:

```bash
~/.config/grok/run-grok.sh --no-sandbox --model grok-4.3 --format text -p "Use real-time X search. For each of these accounts, list their posts from the last 4 weeks that relate to: <track topic terms from topics.yaml>. Accounts: <exactly 3 @handles>. For each post return: handle, ISO date, the post URL, and a one-sentence summary. Only include real posts you can return a URL for; if an account had nothing relevant, say so. Do not run code; just answer."
```

Parse into postings. Drop anything without a real `x.com/...` URL (only-emit-if-fetched still holds).

### 1.7b — Topic-wide discovery (Grok) — this is the self-developing part

For each query in `discovery.queries` (both tracks), run a Grok search across ALL of X (not limited to followed handles):

```bash
~/.config/grok/run-grok.sh --no-sandbox --model grok-4.3 --format text -p "Use real-time X search. Find the most substantive, high-signal posts about: '<query>'. Prioritize posts that teach a concrete tool, technique, finding, or argument over hot-takes. Return recent and ongoing discussions, no time cutoff. For each: handle, ISO date, post URL, one-sentence summary, and whether the author looks like a researcher/practitioner worth following. Return 5-10. Do not run code; just answer."
```

These postings flow into scoring like any other. Authors here who are NOT already in `x_handles` are **new-voice candidates** — see Phase 3.6.

### 1.7c — Bluesky per-handle pull

**Already done by `lit_scan_fetch.py` in Phase 1a** (`bsky_handles.json`). Do not hand-roll a `curl` loop: the old instructions required a shell `for` loop piped into `python3`, which is exactly the shape that stops an unattended run for a Bash approval.

Read `bsky_handles.json` and keep posts that relate to the track topics OR to the broader qualitative-research discourse — any debate, practice, standard, tool, or argument about how qualitative (or computational-social-science) research is done, whether or not AI is involved. Drop only pure personal or genuinely off-topic posts. The point is to keep the field conversation, not just the AI-methods slice. Each item carries `followed_handle`, so a handle returning zero relevant posts several runs running is a retirement signal.

**Handle verification.** If the report shows a handle returning `0 posts in window`, check that the account is actually the scholar before doing anything else. `trenapaulus.bsky.social` sat in this list for months and is a different person entirely, posting film and politics; it was removed on 2026-07-21. A wrong handle fails silently and looks identical to a quiet scholar. Never add a handle to `bluesky_handles` without confirming from the account's own posts that it is the right person.

### 1.7d — Bluesky topic-wide discovery (authenticated searchPosts) — self-developing, mirrors 1.7b

This is the Bluesky analogue of the X discovery pass, and the **main way the scan finds methods scholars who post on Bluesky rather than X** (most sociologists and qual-methods folks migrated there). **Bluesky keyword search requires a login** (unlike the per-handle read in 1.7c, which is public and needs no auth). The unauthenticated search route `public.api.bsky.app/.../searchPosts` returns 403 — do NOT use it. This pass logs in with an app password first.

**Already done by `lit_scan_fetch.py` in Phase 1a** (`bsky_discovery.json`). The script mints a session token from `~/.config/bsky/env` and runs every query in `discovery.bluesky_queries.track_b`. Bluesky keyword search requires a login; the unauthenticated `public.api.bsky.app` search route returns 403 and must never be used.

If the credential is missing or the login fails, the script records `discovery skipped — <reason>` in `fetch_report.json`. Report that reason in the email and never fall back to a manual list.

Read `bsky_discovery.json`. Each item carries `discovery_query`. Keep English posts that are about qualitative-research methods or the qual-research discourse — a method, tool, finding, debate, standard, or argument about how qualitative (or computational-social-science) research is done, whether or not AI is the subject. Drop only personal or genuinely off-topic posts. Keeping the non-AI methods conversation is deliberate: it is what feeds the "What people are talking about" synthesis. These flow into scoring like any other posting (`source_tier: "BSKY"`).

Authors here who are NOT already in `bluesky_handles` are **new-voice candidates** — see Phase 3.6. This pass is what grows the Bluesky follow-list on its own, the same way 1.7b grows the X list.

**Bot accounts:** Bluesky has useful paper-relay bots (e.g. `socpaperbot`, `arxiv-cs-cl`, `cscl-bot`). Keep their *posts* when on-topic — they surface real papers — but do NOT auto-add a clearly automated handle (ends in `bot`, or is an arXiv/feed relay) to `bluesky_handles` as a "voice." Treat bots as a source of items, not people to follow.

### Error handling

If Grok is unavailable or a call errors, skip the X passes (1.7a, 1.7b), set `x_pass_skipped = true`, and note it in the email; never fall back to a manual list. Bluesky fetch failures (per-handle 1.7c or discovery 1.7d): log `WARN` and continue; if every Bluesky call fails, set `bluesky_pass_skipped = true` and note it in the email.

### Error handling

- **429 rate-limit:** retry once after a brief pause. If the second attempt fails, log `WARN: fetch failed` and continue.
- **403/404:** log `WARN: <status>` and continue. Do not retry.
- **Empty response / JS shell:** log `WARN: empty response` — the source may have changed rendering. Flag for investigation in the next review.

### Abort conditions

Judged from `fetch_report.json`, not from impression:

- `arxiv`, `osf` and `journals` all `failed` → abort and report "scan degraded." There is no scan without the paper sources.
- `journals` `failed` or `empty` two runs running → surface it at the TOP of the email, not in the run-notes. This is the source that was silently dark for three months; it does not get to fail quietly again.
- Any single pass `failed` → run everything else, name the failure in the email's run-notes, and put the exact error text in the scan log.

---

## Phase 2 — Normalize postings

For each fetched posting, build:

```
{
  source: "<domain>",
  source_tier: "A" | "B" | "C" | "D",
  title: "...",
  author: "...",
  affiliation: "...",
  published_date: "YYYY-MM-DD",
  url: "...",
  raw_summary: "..." // from RSS or HTML listing
}
```

Drop postings where:
- Language is not English.
- Missing URL (no way to fetch it for verification).

No date filtering — if it's in the active research conversation, include it.

---

## Phase 3 — Verify and extract (only-emit-if-fetched)

For each posting passing Phase 2:

WebFetch the individual URL. Prompt:
> Extract: (1) the 3-5 most specific, concrete, actionable claims or techniques in this post. Named tools, exact filenames, exact commands, specific benchmark numbers, parameter counts, license types — concrete facts, not framing. (2) The central claim or finding in one sentence. (3) Every tool, platform, method, or named concept mentioned — flat list. (4) Publication date if different from metadata. Return structured.

Drop the posting if:
- The URL 404s or fetch fails.
- The fetched title does not match the Phase 2 title.
- Content is substantively empty (< 100 words).

Attach the extraction as `extracted_content` and `mentioned_entities`.

---

## Phase 3.5 — Novelty detection

Load `known_tools.yaml` into a lowercase-normalized set.

For each Phase 3 posting:

1. Normalize each entry in `mentioned_entities` (lowercase, collapse whitespace, strip punctuation).
2. Compare against the known_tools set.
3. For each entity NOT in known_tools, it's a novelty candidate.
4. For each novelty candidate:
   - WebFetch the tool's canonical homepage (Claude picks the best URL — Wikipedia, the tool's own site, or GitHub README) with prompt:
   > In one sentence (20 words maximum): what is this tool, what category of software is it, and what is it used for?
   - If the fetch returns useful content, keep the candidate with its description.
   - If the fetch fails or returns nothing usable, drop the candidate quietly. No hallucinated descriptions.
5. Tag the posting: `new_to_us: [{name, description, source_url}, ...]`.
6. Postings with any `new_to_us` entries are marked for inclusion in the "Worth knowing about" email section regardless of keyword score.

---

## Phase 3.6 — New-voice discovery (self-developing follow-list)

From the Phase 1.7b (X) and Phase 1.7d (Bluesky) topic-wide postings, collect authors whose handle is NOT already in the matching follow-list — `x_handles` for X authors, `bluesky_handles` for Bluesky authors — and NOT already in the matching discovered-voices list.

Track them across runs in seen.json: `voice_candidates[handle] = {platform, substantive_posts, first_seen, track}` where `platform` is `x` or `bluesky`. Count only substantive, on-topic posts (a tool/technique/finding/argument), not reactions or one-liners.

**Auto-add** (when `discovery.auto_add: true`): once an author reaches `discovery.auto_add_min_signal_posts` substantive on-topic posts (this run or cumulatively):
- X authors → add the handle to the matching `x_handles.track_*` in `sources.yaml` and append to `discovered_voices`.
- Bluesky authors → add the handle to `bluesky_handles.track_b` and append to `bluesky_discovered_voices`.

Each appended entry is `{handle, platform, track, why_added, first_seen, last_relevant: <today>, keep: false}`. List every add in the email's NEW VOICES section (tag the platform) so you sees who joined and why. Seed handles are never modified. This is the mechanism that lets the scan grow **both** follow-lists without you.

If `auto_add: false`, do not modify sources.yaml — just list the candidates under NEW VOICES as suggestions, tagged by platform.

---

## Phase 4 — Classify, dedupe, and score

### 4a. Classify

For each posting, assign to one topic from topics.yaml based on content match. A posting can have a primary and secondary topic.

### 4b. Dedupe

Key = normalized `title`, **title only**. Never write a `title|author` key. Two conventions were in use until 2026-07-21 — legacy entries used `title|author` while `scan_seen.py` writes and compares bare titles — so every pre-Jul-21 item was invisible to dedupe and could resurface as new forever. The cache was migrated and title-only aliases added; keep it that way. Author is folded in only when two genuinely different papers share a title.

Use the **`scan_seen.py` helper** (single commands, no prompts): `python3 ~/.claude/scripts/scan_seen.py dedup <this seen.json> <ai-tools-scan seen.json = 11_Tool_Scan_Skills/ai-tools-scan/seen.json> "<title>"` prints NEW/SEEN, or `filter-new <this seen.json> <sibling> <titles_file>` over a written list. The two scans dedup against each other's seen.json.

- Already seen → `returning`, not in email.
- New → add to seen.json (Phase 5b) with `first_seen = today`.

Only `new` postings appear in the email.

### 4c. Score (0–100)

**Anchor author match — up to 25 points:**
- Author in the topic's `anchor_authors` list: +25
- Author in the global `anchor_authors_global` list: +15

**Keyword match from team_priorities.yaml — up to 35 points:**
- +5 per keyword hit
- Weighted by workstream priority:
  - Top workstream: 2x multiplier
  - Second: 1.75x
  - Third: 1.5x
  - Fourth: 1.25x
  - Rest: 1x
- Cap at 35.

**Flagged-topic boost — up to 15 points:**
- +15 if primary topic has `flagged_by: owner` (currently a01 Agent SDK and b01 methods-scholarship).

**Source tier — up to 10 points:**
- A: 10, B: 8, C: 6, **X: 8, BSKY: 8**. Live social is high-value here — it is where emerging tools and concepts surface first (it is how the scan catches the SDK/compound-engineering class of thing).

**Topic priority_boost — final multiplier:**
- After summing all the above, multiply the total by the primary topic's `priority_boost` from topics.yaml (default 1.0; Agent SDK and methods-scholarship are 2.0). This is what floats the SDK and methods items to the top.

**Recency — up to 10 points:**
- Posted within 3 days: 10
- 4–7 days: 6
- 8–14 days (sticky sources only): 3

**Novelty — up to 15 points:**
- +15 if posting has any `new_to_us` entries

**Thresholds:**
- ≥ 60: include in main sections of the email
- < 60: log-only (kept in seen.json and scan log but not in the email)

Items with `flagged_by: chris` topics sort above same-score items within their section.

### 4d. Apply the relevance screen (noise-only)

After scoring, apply `candidate_profile.md`. **This is no longer an adoption filter.** It removes ONLY genuine engineering/industry noise; it does NOT screen on whether something is usable today.

Keep the item if it meets **either**: the **use-it-well test** (a tool, workflow, technique, agent pattern, or concept worth knowing — adoptability not required) or the **methods-scholarship test** (informs AI-for-qualitative/social-science method). When in doubt, keep it.

Move to log-only only if it is purely: kernel/inference optimization, training internals, RLHF/fine-tuning mechanics, parameter-count tradeoffs, GPU economics; self-hosting/training tooling as an engineering end in itself; pure benchmark posts on tasks you doesn't run; governance/board/compute-partnership/fundraising news; or AI-labor/politics commentary with no research-practice or method angle.

A new, not-yet-usable tool or an unfamiliar concept is **not** a reason to drop — that is exactly what the ON THE RADAR section holds.

---

## Phase 5 — Persist

### 5a. Write scan log

Write to `scans/YYYY-MM-DD_scan.md`:

```markdown
# Lit scan — YYYY-MM-DD

## Summary
- N new items fetched
- N included in email
- N log-only (below threshold)
- N novelty candidates surfaced
- Sources fetched: N / N

## Included in email
### <Section name>
#### <Author — Title · Date>
- Score: <N>/100 (breakdown: author +N, keywords +N, flag +N, tier +N, recency +N, novelty +N)
- URL: <URL>
- Proposed reference path: AI_Knowledge_Management/NN_Topic/reference/YYYY-MM_slug.md
- Extracted content: <full Phase 3 extraction>

## Log-only (below threshold)
[... title + url + score + one-line reason it didn't clear ...]

## Novelty candidates
[... each new_to_us entry with description and source URL ...]

## Fetch report
[... paste fetch_report.json verbatim: per-pass status, count, and exact error text ...]

## Failed fetches
[... any WebFetch/Grok failure outside the helper: source + error ...]

## Social pass + follow-list changes
[... X/Bluesky items kept this run; voices auto-added / retired with reasons ...]
```

### 5b. Update seen.json

Add new entries with the helper (no prompts): write a TSV (title⇥url⇥source) with the Write tool, then `python3 ~/.claude/scripts/scan_seen.py add-batch <this seen.json> <today> <tsv_file>`; track new voices with `scan_seen.py voice <seen.json> <today> <@handle> <platform> <topic>`. Don't remove returning entries — they stay forever (you can prune manually if needed).

### 5c. Write known_tools additions suggestions

Write `scans/known_tools_additions_YYYY-MM-DD.yaml` with any novelty candidates that had usable descriptions:

```yaml
# Suggested additions to known_tools.yaml
# Review and merge approved entries manually.

suggestions:
  - name: <tool name>
    description: <one-sentence description from Phase 3.5>
    surfaced_in: <post title>
    surfaced_url: <post URL>
    source_for_description: <homepage or wiki URL>
```

### 5d. Route to topic Inboxes

Added Sep 24, 2026, so the "Proposed reference path" computed in 5a actually reaches the knowledge base instead of sitting in the scan log unused. For every item included in the email, use its topic's `folder` field from `topics.yaml` and append one line to that folder's `summary.md` under a standing `## Inbox (unreviewed)` heading at the bottom (create the heading if missing; create `summary.md` from the stub pattern if the folder has none). Format:

```
- YYYY-MM-DD: <Title> — <one-line insight>. (from lit-scan, see 00_Scan_Archive/YYYY-MM-DD_lit-scan.md)
```

Skip pure-scholarship items with no adoptable angle (papers/preprints/methods critiques) — the Inbox is for candidates that could change what a summary says the team does, not a reading list. This is a routing note for `/weekly-review` to review each week, not a rewrite of the summary itself — don't touch anything else in the file.

Do NOT auto-merge into `known_tools.yaml`. The owner reviews and merges manually.

### 5d. Save weekly recap markdown to AI_Knowledge_Management

Write a plain-markdown version of the email body to `~/lit-scan/archive/YYYY-MM-DD_lit-scan.md`. Same content as the email body, but:

- No HTML tags — convert to markdown headers and lists.
- Remove any "dry run" cover line.
- Section headings lowercase-sentence-case (`## Tools and workflows`), not all-caps like the email version.
- Add a header noting the generation date and a pointer to the full technical scan log.
- Add a footer listing the recipients the email was sent to.

This creates a permanent, browsable archive of every weekly recap as part of AI_Knowledge_Management. Unlike the technical scan log in `09_Literature_Scan_Skill/scans/`, which is internal tooling documentation, this file is written for a human reader and belongs in the main knowledge folder.

### 5e. Self-tune the follow-list (edit sources.yaml in place)

Apply only when `self_tuning: true`. Load → modify → save the same `sources.yaml` (per the edit-in-place rule). Do this for **both** platforms.

- **Auto-add** (if `discovery.auto_add: true`): for each new voice confirmed in Phase 3.6 — X authors into `x_handles.track_*` + `discovered_voices`; Bluesky authors into `bluesky_handles.track_b` + `bluesky_discovered_voices` — appending `{handle, platform, track, why_added, first_seen, last_relevant: <today>, keep: false}`.
- **Auto-retire:** for each `discovered_voices` / `bluesky_discovered_voices` entry with `keep: false` whose `last_relevant` is older than `discovery.auto_retire_after_quiet_weeks`, remove its handle from the matching `x_handles` / `bluesky_handles` and mark the entry `retired: <today>`. **Never** retire seed handles (present as seeds in sources.yaml, not skill-added) or entries with `keep: true`.
- Refresh `last_relevant: <today>` for any discovered handle (either platform) that produced a kept item this run.
- Record every add and retire in both the scan log and the email's NEW VOICES section, so the self-tuning is always visible and reversible.

---

## Phase 6 — Draft email digest (in your voice)

Voice profile loaded in Phase 0. Professional register. No consultant scaffolding.

### The draft call

Use `mcp__google_workspace__send_gmail_message` (auto-sends; must arrive without you doing anything):
- `user_google_email`: <you@example.edu>
- `to`: <you@example.edu>
- `cc`: <collaborator@example.edu>   # optional second recipient
- `body_format`: html
- `subject`: Qualitative research + field — <DD Mon YYYY>

### Structure (top to bottom)

1. **No opening sentence. Ever.** Go straight to the first section header.

2. **Sections in fixed order** (skip any that are empty). The two middle halves — METHODS and FIELD CURRENTS — are the body and carry roughly EQUAL weight; do not let one crowd out the other.
   - **WHAT PEOPLE ARE TALKING ABOUT** — the lead. Three or four short paragraphs of plain-language synthesis telling you what qualitative researchers and your field are actually discussing this cycle, so she keeps up without reading every source. NOT a list of papers. Read across everything fetched (including below-threshold journal and social items, where the general discourse lives) and answer: what are people arguing about right now, what changed since last time, where are the fault lines, and the single thing most worth caring about. Weave papers and people in as evidence with links, but the prose is the point. Obey the Plain-language rule hardest here. If the run is genuinely thin, three honest sentences beat padding.
   - **READ THIS WEEK** — the single most important new paper, essay, interview, or debate to actually sit down with: 2-3 sentences on what it argues and why it matters for her, plus the link. Pick for interest and payoff, not for being the most cited.
   - **METHODS** — the qualitative-methods half, and the feed for her paper. Papers, essays, interviews (e.g. Give Methods a Chance), and live debates on how qualitative research is done: interviewing, fieldwork, coding and analysis, reflexivity, rigor, writing. Lead with the readable and argument-driven; an interview about how a researcher actually worked beats a dry technique paper. For each item, one line on the MOVE and how she'd use it (a technique to try, a debate to cite, a study to model), then the link. Fold the small AI-in-qual-methods thread in here (one or two items at most), tagged so it never dominates.
   - **FIELD CURRENTS** — the substantive half: what is moving in your field. Trending and new work on ethnography of crime and violence (gangs, street life, policing, incarceration) and the political economy of organized crime and criminal governance, drawn from OOIR's trending feeds, her journals, and the field blogs (Broadstreet, Temple of Sociology, Contexts). For each: one line on what it finds or argues and why it matters for the Chicago/Medellin work, then the link. This is how she situates her own work and stays current.
   - **FROM THE FIELD** — the informal layer, not optional filler. **Two or three items, never zero if the material exists.** What people are saying and doing outside the journals: a blog or Substack argument, a sharp Bluesky or X post, a workshop or CFP, a journal changing a policy, a practitioner reporting what broke or worked. Include an item when it carries a *position, a practice, or a number*. Exclude bare reaction and hot-takes. One or two sentences each, with the link; quote the person's own words when the words are the point.
   - **NEW VOICES** — scholars the discovery pass surfaced this week: handle, one line on what they study, and whether the scan auto-added or retired them.
   - **EMERGING** — early-stage ideas, frameworks, or tools worth knowing even if unproven. Max 3, one sentence each.

   Skip any section with zero items. Don't force a section to exist.

3. **Ranking within sections:** sort by final score descending. Items matching `flagged_by: chris` topics sort above same-score items.

### Plain-language rule (applies to the whole email, hardest on the synthesis)

Write for a smart reader who is NOT a methods specialist and does not know the jargon. This is deliberate: assume the reader does not follow a lot of the expert language, so the scan must not use it unexplained.

- No unexplained jargon. If a technical term is genuinely needed, gloss it plainly in the same breath: "inter-rater reliability (whether two coders agree)", "reflexive thematic analysis (a reading-and-interpreting method where the researcher's own judgment is part of the analysis, not a bias to scrub out)". If explaining it would take a second clause every time, ask whether the term is needed at all.
- Reach for the ordinary word. "How they checked it" over "the validation protocol"; "sorting text into categories" over "coding" on first mention; "made-up interview answers generated by an AI" over "synthetic respondents".
- Say what a paper or debate MEANS for her, not only what it claims. She should finish a paragraph knowing why it matters, in words she would use herself.
- Short sentences, one idea each. No throat-clearing, no stacked clauses.
- Plain is not dumbed-down. Keep the substance and the disagreements sharp; just say them in plain words.

### HTML structure

```html
<h2>METHODS</h2>

<h3>Author (affiliation) — Title · Date</h3>
<p>Lead sentence or direct dive into bullets.</p>
<ul>
  <li>Specific claim, technique, or finding.</li>
  <li>Another specific claim.</li>
</ul>
<p><a href="URL">URL</a></p>
```

### Per-item writing rules

**Two modes, depending on what the post is about.**

**Summary mode** — for posts about a finding, report, release, or argument. 2–3 sentences total: what happened, what it's relevant to, and then the link. Do not explain internals. Do not list every detail. The reader needs enough to decide whether to click through, not a full briefing.

Example (good): *"Lambert published the first ATOM Report this week, tracking which open-source AI models are actually being adopted. Relevant to the reproducibility question Chris raised: if you're pinning a model for a longitudinal study, you need to know which ones will still have community support."*

Example (bad — too long): *"Lambert published the first ATOM Report, a technical report tracking which open language models are actually getting used, using a new Relative Adoption Metric (RAM) that normalizes download and deployment signals across model size and time. A RAM score above 1 means a model is on track to become a top-10 most-downloaded open model. The report covers GPT-OSS growth, inference market share, and Chinese mid-tier players (Moonshot, MiniMax, Zhipu)."*

**Detail mode** — for posts that enumerate multiple specific techniques or tools. Use bullets, each listing one specific thing with enough detail to understand it: filenames, commands, mechanisms, specific names.

Example (good): *"Points Claude Cowork at his personal website repo and auto-generates a voice skill file at `.claude/skills/paul-voice/skill.md`. Claude extracts style patterns from existing prose without manual curation."*

**Other rules (both modes):**

- Pass the Chris-conversation test — would Chris say "I didn't know that" or "so what?"
- Cross-reference items when one illuminates another ("the empirical complement to X"). Naming a real relationship is doing work.
- Keep vocabulary plain. Spell out acronyms once on first use in 3–5 words. Don't add parenthetical explanations beyond that.
- Drop technical minutiae the team doesn't need: parameter counts, benchmark numbers without context, architecture debates, kernel speedups, license types. These only belong when the item is specifically about those things *for a research-relevant reason*.
- Drop footguns and gotchas unless the team would actually hit them. "Elicit's academic search can't extract references" is only worth mentioning when the team is about to use Elicit. Save it for when the tool enters their active list.

### "Worth knowing about" section format

```
<h3>Tool Name</h3>
<p>One-sentence description of what the tool is, extracted from the tool's homepage.</p>
<p>Surfaced in: <a href="POST_URL">Post title</a></p>
```

### Out of scope (belongs in /ai-tools-scan, not here)

This is a qualitative-research newsletter, not an AI newsletter. AI-tool releases, model launches, benchmarks, SDK/Claude Code features, and general "using AI well" content do NOT go here — they are the sibling scan's job and are dropped by the Phase 4d screen. The only AI content that belongs is the small AI-in-qualitative-methods thread folded into METHODS (one or two items at most). If an AI item is really about a tool or a model rather than a qualitative-method argument, drop it or leave it to /ai-tools-scan.

### Forbidden phrases and patterns

- "This week's scan surfaced..."
- "It's important to note..."
- "Why this matters for our projects..."
- "Worth reading..."
- "Light on specifics..."
- "The author is a [long bio]..."
- Stock adjectives (compelling, insightful, robust, fascinating, powerful)
- Author bios beyond one-line affiliation
- Bullet lists inside items that aren't actually technique enumerations
- Em-dashes of any kind. we do not use them; rewrite with commas, colons, periods, or parentheses.
- Any sentence that could be cut without losing a fact or a move
- Raw parameter counts, benchmark scores, or speedup ratios outside a specific team-relevant context
- CLI vs MCP debates, XML vs markdown debates, architecture choices — unless the team is making that exact decision right now
- Inference optimization, kernel speedups, self-hosting specifics, training dynamics
- References to "open weights" or "open-source models" unless the team has a specific use case for them

### Closing (two lines, no scaffolding)

```
<p>Follow-list this week: <auto-added: @x, @y · retired: @z — or "no changes">. <If the X pass was skipped, say: "X pass skipped (Grok unavailable)."></p>

<p>Full log: <absolute path to scans/YYYY-MM-DD_scan.md></p>
```

### Length target

- The "What people are talking about" synthesis runs about 250–350 words. It is the priority; never cut it to hit a length.
- ≤ 1200 words for a typical 7–10 item week, synthesis included.
- Hard cap: 1600 words.
- If over, cut the weakest item cards rather than the synthesis or the strong items.

### Revision panel

Run Strunk, White, Barnard, Wright in your head before finalizing the draft. If any would object, cut.

---

## Phase 7 — Terminal report

Print a concise summary:

```
Lit scan complete — <date>
  New items: N
  Included in email: N
  Worth knowing about: N
  Log-only: N
  Sources fetched: N/N (N warnings)
  Scan log: ~/lit-scan/scans/<date>_scan.md
  Known tools additions suggested: N  (review: <path>)
  Follow-list: +N new voices, -N retired
  Gmail draft: <draft ID>
```

---

## Social pass (now automated — see Phase 1.7)

X and Bluesky are scanned live every run, each with a per-handle pull AND topic-wide discovery: X via the Grok CLI (per-handle in 1.7a + discovery in 1.7b), Bluesky via its public read API (per-handle in 1.7c + discovery in 1.7d). Both follow-lists live in `sources.yaml` (`x_handles`, `bluesky_handles`, `discovery.queries`, `discovery.bluesky_queries`, `discovered_voices`, `bluesky_discovered_voices`) and the scan maintains both itself (Phase 3.6 + 5e).

Only **LinkedIn** has no open API; check it by hand if you want it. There is no other manual review list.

---

## Failure modes and guards

- **URL hallucination:** only-emit-if-fetched is the primary guard. Never emit a URL that wasn't successfully WebFetched in this run.
- **Stale date confusion:** never trust "posted X days ago" relative strings. Parse actual dates or treat as unknown.
- **Source rendering change:** if a Tier B source returns empty or a JS shell, log the warning and continue. Flag in the terminal report for investigation next week.
- **Novelty false positives:** the tool-homepage fetch is the guard — if the homepage fetch fails or returns nothing usable, drop the candidate. No hallucinated descriptions for unknown tools.
- **Duplicate across sources:** seen.json dedupe catches this.
- **Scan degradation:** if successful fetches drop > 30% below the previous scan, log WARN and surface it in the terminal report.
- **Sparse Track B is fine:** the methods-scholarship and reproducibility topics (b01/b02/b03) will be thin some weeks — the field is young. Don't force items in. Zero hits is fine, and is itself signal for the methods paper.

---

## What this scan does NOT do

- Auto-sends the weekly email to you (scheduled, no manual step). Sends to no one else.
- Does not auto-create reference files in knowledge-base folders.
- Does not auto-update known_tools.yaml (suggestions only; manual review required).
- Reads X via the Grok API and Bluesky via its public API — it does not scrape either, and does not touch LinkedIn (no open API; check it by hand if you want it).
- Does not surface items older than 7 days (14 for sticky journals).
- Does not replace Monday morning human review. It is a pre-filter, not a decision.

---

## Schedule

Run every **Monday morning at 08:00 ET**. You review the Gmail draft and the scan log over Monday morning coffee, forwards or edits, and then manually processes approved `known_tools_additions_YYYY-MM-DD.yaml` suggestions. Schedule to be set up via `/schedule` once the skill is stable.

---

## Dependencies

- `topics.yaml`, `sources.yaml`, `team_priorities.yaml`, `known_tools.yaml` (must exist in this folder)
- `~/.claude/voice/WRITING_VOICE.md`
- Google Workspace MCP (for Gmail draft)
- WebFetch tool
- Read / Write tools for seen.json and scan logs

## Related files

- `README.md` — handoff documentation for successors
- `scans/` — weekly scan logs and known_tools suggestions
