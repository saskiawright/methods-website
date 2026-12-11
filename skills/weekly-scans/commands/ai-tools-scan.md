---
description: "Weekly email on what people are saying about AI in research, plus any tool that would change a step of your own workflow, with evidence. Use when you want your weekly AI scan."
---

# /ai-tools-scan: weekly AI scan

A weekly read of what people are saying and finding about AI, sent to you by email. Two things ship, and nothing else:

1. **Discussion.** What people are talking about: in AI generally, in AI for academics and research, and in AI for qualitative research. This is the bulk of the email.
2. **Changes to your steps.** Your steps are the parts of your own workflow listed in `sources.yaml` (for example transcribing interviews, cleaning transcripts, coding). A tool, skill or method ships only if it would change how you do one of them. "New and relevant" is not enough: most weeks this section is empty, and that is correct.

Settings live in `~/.claude/weekly-scans/config/ai-tools-scan/sources.yaml`. Edit that, not this file.

Sibling: `/lit-scan` (the literature email). The two share one optional X pass and check each other's `seen.json`.

## Before first use

**Easiest way to install:** give Claude Code the link to this page and say "install this skill for me". The steps below are what it will do.

This skill does not work straight from a download. It needs:

1. **The whole `weekly-scans` folder** copied to `~/.claude/weekly-scans/`, and this file copied to `~/.claude/commands/`.
2. **Python 3 with PyYAML** (`pip3 install pyyaml`).
3. **Your own steps** written into `config/ai-tools-scan/sources.yaml`: the parts of your workflow a tool would have to improve, and what you do for each now. The downloaded file holds examples.
4. **An email connector** in Claude, if you want it emailed. Without one it prints in chat.
5. Optional: the `gh` command for GitHub searches, and a paid Grok setup for X.

You do not have to do this by hand. Run `/ai-tools-scan` and it will walk you through it.

## First run: guided setup

At the start of every run, check each item below in order. At the first one that is not done, stop, tell the reader the one thing to do in plain words, and ask them to reply "done" before you check again. One step at a time.

1. `~/.claude/weekly-scans/scripts/scan_seen.py` exists. If not: the folder was not copied; say where it goes.
2. `python3 -c "import yaml"` succeeds. If not: give the install command.
3. `sources.yaml` no longer contains the word `EXAMPLE`. If it does: ask the reader to describe how they get from a recorded interview to a finding, step by step, and what tool they use at each step. Write the `steps` list from their answer, with a `now` line for each, and show it for a yes.
4. Ask which newsletters, blogs or people they already read on AI, and which research software they use. Write `discourse_sources` and `vendor_sources`, opening each address once to check it loads.
5. Email: ask whether they want it emailed and to which address; write `email_to` and `email_from`.
6. Run once as a dry run and show the draft. Ask what was wrong with it, and adjust `sources.yaml` from the answer.

Steps 4 to 6 have no file to check, so they run only while `setup_complete` in `sources.yaml` is not `true`. After step 6, set `setup_complete: true`. Once all six pass, skip this section silently on later runs.

## Usage

```
/ai-tools-scan            # Full scan: sends the email, updates seen.json
/ai-tools-scan --dry-run  # Fetch and draft, print in chat, skip email and seen.json
```

## Design rules (DO NOT VIOLATE)

1. **Only-emit-if-fetched.** Every URL in the email was opened in this run or is a post URL in the X pass cache. No invented URLs.
2. **The change test (hard gate for anything that is a tool, skill, app, model or method).** It ships in CHANGES TO YOUR STEPS only if all three hold:
   - It bears on one named step, and you can state in one sentence what the reader does for that step now (the `now` line in `sources.yaml`).
   - It would change what the reader does: it does the step better, cheaper or more safely, or it shows the current way fails.
   - There is evidence: a head-to-head comparison, a measured result, a published evaluation, a credible report of a failure, or real adoption by named researchers. A launch announcement, a README's claims or a star count is not evidence.

   Anything that fails goes to log-only with the reason (`redundant with current setup`, `no evidence`, `not one of the steps`). When unsure, it fails. Never pad this section.

   **One exception: `vendor_sources`.** A real release from software listed there ships under the label **Vendor release** even when it changes nothing, in one or two sentences: what shipped and what it does. Marketing posts with no release behind them do not count.
3. **The discussion test.** A topic ships in WHAT PEOPLE ARE TALKING ABOUT if at least two independent sources from this run are discussing it, it can be explained plainly as what it is, what set it off, and why it matters, and it is not a repeat of a topic in the last three scans unless something new happened. Named ideas, practices, findings, institutional decisions and live arguments all count. Empty hype and predictions do not.
4. **Privacy.** Nothing about the reader's own data, participants or projects goes to any search or outside service. Search prompts are the fixed generic ones.
5. **No permission prompts, so this can run unattended.** No shell pipes, heredocs or command substitution. Read/Write/Edit for files, `python3 ~/.claude/weekly-scans/scripts/scan_seen.py <cmd> ...` for `seen.json`, single commands only.

---

## Phase 0: Load context

Read, aborting if `sources.yaml` is missing:

1. `sources.yaml` and `~/.claude/weekly-scans/config/ai-tools-scan/seen.json` (initialize `{}` if missing). The sibling's is `~/.claude/weekly-scans/config/lit-scan/seen.json`.
2. `~/.claude/weekly-scans/config/x_pass.yaml`.
3. The `now` line of each entry under `steps`. The change test is judged against these sentences.
4. The three most recent scan logs in `~/.claude/weekly-scans/config/ai-tools-scan/scans/`, to know which topics were already covered.

---

## Phase 1: Gather

### 1.1 The shared X pass (optional)

Read `x_pass.yaml`. If `enabled` is false, skip X and say "X pass off" in the closing line. Otherwise look in its `cache_folder` for a file dated within `cache_fresh_days`: if one exists, Read it and make no calls; if not, run every `topic_call` and `handle_call` one at a time, each as the single `command` with its `prompt` plus `prompt_suffix`, retry a failed call once, and Write all results verbatim to `<cache_folder>/YYYY-MM-DD.md`, with `FAILED: <error>` under any call that failed. Never exceed `max_calls`. Use the sections whose `feeds` is `ai-tools-scan` or `both`. Drop any post with no URL, no date, or a date outside `window_days`.

### 1.2 Bluesky (free)

`python3 ~/.claude/weekly-scans/scripts/lit_scan_fetch.py bsky-discovery --out <scratch_dir> --since-days 14`, then Read the JSON and keep the posts about AI in research. This uses the Bluesky queries in the lit-scan `sources.yaml`; it returns nothing if none are set.

### 1.3 Blogs, newsletters and news (WebFetch)

Fetch every entry in `discourse_sources`, `launch_sources` and `vendor_sources` by its `fetch_strategy`:

- `static_html`: *List the most recent posts on this page. For each: exact title, date, direct URL, one-sentence description.*
- `substack_rss`: fetch the feed and list entries the same way.
- `json_api`: parse hits (title, url, date, points).

Then two or three WebSearch calls for news on AI in research and qualitative research (journal and funder policies, new studies, software changes). Open anything used.

**Errors.** 429: retry once, then log a warning. 403/404: log a warning. Abort as "scan degraded" only if more than half the sources fail.

### 1.4 GitHub, for your steps only (optional)

Skip if `github_discovery.enabled` is false or `gh auth status` fails. For each query, one at a time:

```bash
gh search repos "<query>" --sort=updated --limit 10 --json fullName,description,url,pushedAt,stargazersCount,isArchived
```

Drop archived repos, repos with no push in 12 months, coursework and personal dotfiles. Whatever survives is only a candidate for the change test. Stars are not evidence.

---

## Phase 2: Find the discussion

Lay out everything gathered and group it into topics: things more than one source is talking about. Sort each topic into one of the `circles` in `sources.yaml`. Apply the discussion test (rule 3). For each surviving topic, open the two or three strongest sources in full. Rank by how much the reader would want to hear about it, not by volume. The top three are written out in full. The next five to eight are the **bench**: one-liners with links, so the reader sees the whole menu.

## Phase 3: Run the change test

For every tool, skill, app, model feature or method that turned up anywhere in Phase 1, apply rule 2 against the `now` sentences. For each survivor, open its own page (not coverage of it) and the evidence, and confirm both.

Major model releases and changes to the reader's own AI tools that do not pass the change test but that they would notice in daily use are candidates for ALSO NOTED (three at most).

## Phase 3.5: Dedupe

Key = normalized title. `python3 ~/.claude/weekly-scans/scripts/scan_seen.py dedup <this seen.json> <lit-scan seen.json> "<title>"` prints NEW or SEEN. Tools already seen do not return. A topic may return only with a new development, and the write-up says what is new.

---

## Phase 4: Draft and send the email

Send with whichever email connector is set up, to the address in `sources.yaml` under `email_to`. If no email tool is connected, or the sending account is not the one named in `email_from`, do not send: print the email in chat and say why.

### Structure (no opening sentence)

1. **WHAT PEOPLE ARE TALKING ABOUT**: the top three topics, most interesting first. For each:
   - A heading: the topic as a plain claim or question, tagged with its circle in brackets.
   - One short paragraph (60 to 110 words): what it is, what set it off, who is saying what (each named voice linked), and why the reader would care. One short direct quote at most.
   - **Practice behind it:** one line naming any copyable practice people have published on it (a setup, a prompt, a tool, a habit), linked, or "none yet".
2. **ALSO BEING DISCUSSED**: the bench, five to eight more topics, one line each. Fewer if fewer passed the test; never pad.
3. **CHANGES TO YOUR STEPS**: only items that passed rule 2. For each: the step and the item's name, then **Now:** what the reader does. **Change:** what this would change. **Evidence:** the comparison, result or failure, with its link. **Get it:** install line or link. If nothing passed: one line, "No changes to your steps this week." Vendor releases go under their own sub-heading after that.
4. **ALSO NOTED**: three one-line items at most.
5. **Closing line**: sources fetched and failed, X pass status, and the log path.

### Writing rules

- Write for a reader who is not an engineer. Gloss jargon in the same breath: "MCP (the protocol that lets an AI assistant call another program)".
- Discussion paragraphs explain an argument; they are not a list of posts. A reader should be able to repeat the point to a colleague.
- No stock adjectives, no company bios, no funding figures, no star counts.
- No sentence that could be cut without losing a fact.

### Length

About 800 words, hard cap 1,000. Over budget: cut ALSO NOTED first, then the weakest bench lines.

---

## Phase 5: Persist

1. **Scan log** to `~/.claude/weekly-scans/config/ai-tools-scan/scans/YYYY-MM-DD_scan.md`: the `now` sentences; the top three topics with all their source links; the bench with every link gathered; every tool considered with its change-test verdict and reason; failed fetches.
2. **seen.json**: `scan_seen.py add-batch <this seen.json> <today> <tsv_file>` (title, tab, url, tab, source) for everything shipped and everything rejected by the change test, so rejected tools do not come back.

## Phase 6: Report in chat

```
AI scan complete: <date>
  Topics: 3 in full, N on the bench
  Step changes: N shipped, N rejected (redundant: N, no evidence: N)
  Sources: N ok / N failed   X: <off | cache reused | pass run, N calls | failed>
  Email: <sent to X | not sent, reason>
  Scan log: <path>
```

## What this does not do

- Does not list tools because they are new. A tool ships only through the change test.
- Does not send anything about the reader's own data to an outside service.
