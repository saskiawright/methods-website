---
description: "Weekly literature email: reads the journals, preprints, blogs and Bluesky accounts in your field and writes one digest of what is new, from your own topics and sources. Use when you want your weekly literature scan or new papers in your field."
---

# /lit-scan: weekly literature email

Reads the literature your work answers to and boils it down to ONE email a week, so you subscribe to nothing. It covers journals, preprints, blogs and newsletters, working papers and news, Bluesky and (optionally) X.

Everything about you lives in the settings files in `~/.claude/weekly-scans/config/lit-scan/`: `topics.yaml` (what you care about, in priority order), `sources.yaml` (where to look), `priorities.yaml` (your current workstreams) and `relevance.md` (who the email is for). Edit those, not this file.

Sibling: `/ai-tools-scan` covers AI discussion and tools. The two share one optional X pass and check each other's `seen.json` so nothing is sent twice.

## Before first use

**Easiest way to install:** give Claude Code the link to this page and say "install this skill for me". The steps below are what it will do.

This skill does not work straight from a download. It needs:

1. **The whole `weekly-scans` folder** copied to `~/.claude/weekly-scans/`, and this file copied to `~/.claude/commands/`.
2. **Python 3 with PyYAML** (`pip3 install pyyaml`).
3. **Your topics and sources** filled into the four settings files. The downloaded ones hold examples.
4. **An email connector** in Claude (Gmail or similar), if you want the digest emailed. Without one it prints in chat.
5. Optional: a free Bluesky app password in `~/.config/bsky/env` (two lines, `BSKY_HANDLE=` and `BSKY_APP_PASSWORD=`) for topic search on Bluesky, and a paid Grok setup for X.

You do not have to do this by hand. Run `/lit-scan` and it will walk you through it.

## First run: guided setup

At the start of every run, check each item below in order. At the first one that is not done, stop, tell the reader the one thing to do in plain words (with the exact command if there is one), and ask them to reply "done" before you check again. One step at a time, never a list of everything at once.

1. `~/.claude/weekly-scans/scripts/lit_scan_fetch.py` exists. If not: the folder was not copied; say where it goes.
2. `python3 -c "import yaml"` succeeds. If not: give the install command.
3. `topics.yaml` no longer contains the word `EXAMPLE`. If it does: interview the reader instead of sending them to edit a file. Ask what they research, in their own words, then which three to five questions they most want to follow, in order. Write `topics.yaml` for them and show it for a yes.
4. `sources.yaml` journals: ask which journals they read or wish they read. Look up each ISSN on the journal's own page, write the entries, and show them for a yes. Then ask for any blogs, newsletters or Bluesky accounts they follow.
5. `relevance.md` and `priorities.yaml`: ask who the email is for and what they are working on this term; write both. If they want X searched (it costs money), rewrite the `your_field` prompt in `~/.claude/weekly-scans/config/x_pass.yaml` from their topics and set `enabled: true`; otherwise leave X off.
6. Email: ask whether they want the digest emailed and to which address; write `email_to` and `email_from` into `sources.yaml`. If no email connector is available, say the digest will print in chat.
7. Run `/lit-scan --dry-run` logic once and show the draft. Ask what was wrong with it, and adjust the settings files from the answer.

Steps 4 to 7 have no file to check, so they run only while `setup_complete` in `sources.yaml` is not `true`. After step 7, set `setup_complete: true`. Once all seven pass, skip this section silently on later runs.

## Usage

```
/lit-scan              # Full scan: sends the email, updates seen.json
/lit-scan --dry-run    # Fetch and score, print the draft; skip email, seen.json and follow-list edits
```

## Design rules (DO NOT VIOLATE)

1. **Only-emit-if-fetched, and a failure is a failure.** Every URL in the email or scan log came back from a real fetch in this run: the `lit_scan_fetch.py` helper, a WebFetch that returned content, or a post URL in the X pass cache. No URL from memory or from a search snippet. A failed fetch is recorded as a failure. It is never written to `seen.json`, never counted, and never described as if it had succeeded. A thin week reported honestly is a good week. A padded week is a broken scan.
2. **The reader's interests decide what ships.** `topics.yaml` order is priority order. Anything mainly about a `low_interest` subject goes to log-only; one such item per email at most, never in the lead.
3. **No bare links.** Every item has one or two sentences saying what it finds or argues and why that matters for the reader's work. A title and a link with no sentence is a failed item: write the sentence or cut the item.
4. **Time windows.** Papers and essays: no cutoff if newly published or newly being discussed. Social posts: dated within the last 30 days; an undated post is dropped.
5. **The scan proposes; the reader decides.** Never edit `topics.yaml` on your own.
6. **X costs money; Bluesky is free.** Never make an X call beyond the shared pass in Phase 1.4.
7. **No permission prompts, so this can run unattended.** No shell pipes, heredocs, loops or command substitution. Every step has a single-command form:
   - Fetching: `python3 ~/.claude/weekly-scans/scripts/lit_scan_fetch.py all --out <dir>`
   - Dedupe and seen.json: `python3 ~/.claude/weekly-scans/scripts/scan_seen.py <cmd> ...`
   - Reading results, writing logs: Read / Write / Edit tools

---

## Phase 0: Load context

Read from `~/.claude/weekly-scans/config/lit-scan/`. Abort if `topics.yaml` or `sources.yaml` is missing.

1. `topics.yaml`, `sources.yaml`, `priorities.yaml`, `relevance.md`
2. `~/.claude/weekly-scans/config/lit-scan/seen.json` (initialize `{}` if missing). The sibling's is `~/.claude/weekly-scans/config/ai-tools-scan/seen.json`.
3. `~/.claude/weekly-scans/config/x_pass.yaml`

## Phase 0.5: This week's work (optional)

If the reader keeps notes on what they are working on (a handoff file, a project status page, a to-do list), `sources.yaml` may name them under `this_week_files`. Read each, skipping any that is missing, and write down up to eight **themes of the week** in generic academic terms ("what happens when tenants organize", "testing whether two coders agree"). An item that bears on a theme gets the this-week boost in Phase 4.

**Privacy.** Themes are for scoring only. Nothing from those files (no participant, no name, no quote) goes to any search or outside service, and nothing but the generic theme label appears in the email.

---

## Phase 1: Fetch

### 1.1 The API passes: ONE command

```bash
python3 ~/.claude/weekly-scans/scripts/lit_scan_fetch.py all --out <scratch_dir> --since-days 45
```

It fetches arXiv, SocArXiv, every journal in `tier_c_journals`, both Bluesky passes and a recent-papers pass, and writes one JSON file per pass plus `fetch_report.json`. Read the JSON files.

**Do not invent a fetch route.** If a pass fails, `fetch_report.json` says so and you report that failure. The tested routes live in the script:

| Pass | Route | Note |
|---|---|---|
| `arxiv` | `export.arxiv.org/api/query` | never the website, never a search engine |
| `osf` | `api.osf.io/v2/preprints/` | preprint pages are JavaScript shells |
| `journals` | `api.crossref.org/journals/<issn>/works` | ISSNs in `sources.yaml` |
| `bsky-handles` | `public.api.bsky.app` getAuthorFeed | no login needed |
| `bsky-discovery` | `bsky.social` searchPosts | needs `~/.config/bsky/env`; without it, empty |
| `trending` | Semantic Scholar paper search | recently published, not "most shared"; often rate-limited |

Copy `fetch_report.json` verbatim into the scan log. It is the run's honesty record.

### 1.2 Blogs and newsletters (WebFetch)

For each `tier_b_substacks_and_blogs` entry without a `status: broken` flag:

- `substack_rss`: fetch `https://<domain>/feed`. Prompt: *List every post in this RSS feed. For each: exact title, publication date in ISO format, direct URL, author, and the first 2-3 sentences.*
- `static_html`: fetch the `index_url`. Prompt: *List the 8 most recent posts on this site. For each: exact title, date, URL, 2-sentence summary.*

### 1.3 Working papers, reports and news

Fetch every `tier_b_reports_and_news` entry the same way, then run the `news_searches` (four WebSearch calls at most) and open anything you mean to use. A news item ships only with a fact in it (a result, a number, a decision), never as a headline.

### 1.4 X, from the shared pass (optional)

Read `x_pass.yaml`. If `enabled` is false, skip X and say "X pass off" in the email's closing line.

If enabled, look in its `cache_folder` for a file dated within `cache_fresh_days`. If one exists, Read it and make no calls. If not, run every `topic_call` and `handle_call`, **one at a time**, each as the single `command` with its `prompt` plus `prompt_suffix`. Retry a failed call once. Write all results verbatim to `<cache_folder>/YYYY-MM-DD.md`, one heading per call id, with `FAILED: <error>` under any call that failed. Never exceed `max_calls`. Use the sections whose `feeds` is `lit-scan` or `both`. Drop any post with no URL, no date, or a date outside `window_days`.

### 1.5 Bluesky (already fetched in 1.1)

Keep posts that carry a finding, an argument, a paper, a program result or a practice on a topic in `topics.yaml`. Drop personal and off-topic posts.

- **Handle check.** A handle returning nothing may be the wrong person. Check the account's own posts before trusting or adding any handle.
- **Bots** (paper relays): keep their posts when on-topic, never add them as voices.

### Abort conditions (from `fetch_report.json`)

- `arxiv`, `osf` and `journals` all `failed`: abort and report "scan degraded".
- Any single pass `failed`: run everything else and name the failure in the closing line.
- 429: retry once. 403/404: log a warning, no retry.

---

## Phase 2: Normalize

```
{ source, source_tier, title, author, published_date, url, raw_summary }
```

Drop postings with no URL.

## Phase 3: Verify and extract

Before fetching anything, cut the list: score every posting roughly on title and summary against `topics.yaml` and the week's themes, drop `low_interest` and off-topic postings, and keep the best 40 at most.

WebFetch each survivor. Prompt:
> Extract: (1) the central finding or argument in one sentence; (2) the 3 most specific facts: what was studied, where, with what evidence, and what number or result; (3) every program, organization, place, method or tool named; (4) the publication date.

Drop the posting if the URL fails, the fetched title does not match, or the content is under 100 words. A journal article behind a paywall may be verified from its Crossref abstract in the helper's JSON instead.

## Phase 3.5: New voices (Bluesky)

Authors in `bsky_discovery.json` not already in `bluesky_handles`: track with `scan_seen.py voice <seen.json> <today> <handle> bluesky <topic>`. At `discovery.auto_add_min_signal_posts` substantive on-topic posts, and only after checking the account is the scholar, add the handle to `bluesky_handles.track_b` and record it under `bluesky_discovered_voices`. Retire discovered handles that stay quiet past `auto_retire_after_quiet_weeks`; never retire handles the reader added.

---

## Phase 4: Classify, dedupe, score

**Classify.** Give each posting a primary topic from `topics.yaml`. Mark it `low_interest` if that is mainly what it is about.

**Dedupe.** Key = normalized title only. `python3 ~/.claude/weekly-scans/scripts/scan_seen.py dedup <this seen.json> <ai-tools-scan seen.json> "<title>"` prints NEW or SEEN. Only new postings go in the email.

**Score (0 to 100).**

- Anchor author for the topic: +25
- Keywords from `priorities.yaml`: +5 per hit, weighted 2x / 1.75x / 1.5x / 1.25x / 1x by workstream order, cap 35
- This-week boost: +20 if it bears on a Phase 0.5 theme
- Source: journals, preprints and reports 8 to 10; social posts 6
- Recency: within 7 days 10, within 30 days 5
- Low interest: -40
- Multiply the total by the primary topic's `priority_boost`

At or above 60: eligible for the email. Below: log-only.

**Relevance screen.** Apply `relevance.md`. Anything failing it goes to log-only whatever its score.

---

## Phase 5: Persist

1. **Scan log** to `~/.claude/weekly-scans/config/lit-scan/scans/YYYY-MM-DD_scan.md`: counts; the week's themes; each included item with score breakdown, URL and extraction; log-only items with one-line reasons; `fetch_report.json` verbatim; failed fetches.
2. **seen.json**: Write a TSV (title, tab, url, tab, source) and run `scan_seen.py add-batch <this seen.json> <today> <tsv_file>`.
3. **Follow-list**: apply Phase 3.5 edits to `sources.yaml` in place and log each one.

---

## Phase 6: Draft and send the email

Send with whichever email connector is set up, to the address in `sources.yaml` under `email_to`. If no email tool is connected, or the sending account is not the one named in `email_from`, do not send: print the email in chat and say why.

### Structure (skip any empty section; no opening sentence)

1. **WHAT PEOPLE ARE TALKING ABOUT**: the lead. 250 to 350 words of plain synthesis in three or four short paragraphs, ordered by the reader's priorities. Weave papers and people in as evidence with links. If the week is thin, three honest sentences.
2. **READ THIS WEEK**: the one piece to sit down with. Two or three sentences on what it argues and why it matters, and the link.
3. **THIS WEEK'S WORK**: up to three items that bear on a Phase 0.5 theme. Each opens with the theme in bold, then what the item adds to it, then the link.
4. **One section per topic** in `topics.yaml`, in order. For each item: what it finds or argues, and what it means for the reader's question.
5. **FROM THE FIELD**: two or three informal items: a sharp post, a practitioner reporting what broke or worked, a call for papers, a policy change.

Within a section, sort by score.

### Item format

```html
<h2>TOPIC NAME</h2>
<p><b>Author, "Title"</b> (Journal or source, date). One or two sentences: what it finds or argues, and why it matters. <a href="URL">Link</a></p>
```

### Plain-language rule

Write for a smart reader who is not a specialist in the item's subfield. Gloss a technical term in the same breath or use the ordinary word. Short sentences, one idea each.

### Forbidden

- Any opening line, any closing summary
- "This week's scan surfaced", "It's important to note", "Worth reading"
- Stock adjectives (compelling, insightful, robust, fascinating, powerful)
- Any sentence that could be cut without losing a fact

### Closing (two lines)

```
<p>Follow-list: <added / retired, or "no changes">. <Failures: named, or omitted if none>.</p>
<p>Full log: <path to the scan log></p>
```

### Length

At most 1,200 words for a typical week, hard cap 1,600. Over budget: cut the weakest items, never the synthesis and never an item's sentences.

---

## Phase 7: Report in chat

```
Lit scan complete: <date>
  New items: N   In email: N   Log-only: N
  Sources: N ok / N failed   X: <off | cache reused | pass run, N calls | failed>
  Follow-list: +N / -N
  Scan log: <path>
  Email: <sent to X | not sent, reason>
```

## Failure modes and guards

- **URL hallucination:** only-emit-if-fetched.
- **Stale dates:** never trust "posted X days ago"; parse a real date or treat as unknown.
- **Link-list decay:** check rule 3 in a final read-through.
- **Scan degradation:** if successful fetches drop more than 30% below the previous scan, say so in the closing line.
- **Thin weeks are fine.** Do not pad.
