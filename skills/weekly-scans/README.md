# Weekly scans: /lit-scan and /ai-tools-scan

Two skills for Claude Code that each send one email a week. `/lit-scan` reads the journals, preprints, blogs and Bluesky accounts in your field and writes one digest of what is new. `/ai-tools-scan` reads what people are saying about AI in research and tells you only about tools that would change a step of your own workflow.

Made by Saskia Wright for the AI Qualitatively field log (aiqualitatively.com).

## What you need

- Claude Code
- Python 3 with PyYAML (`pip3 install pyyaml`)
- An email connector in Claude (Gmail or similar) if you want the digests emailed
- Optional: a free Bluesky app password, the `gh` command, a paid Grok setup for X

## Install

**Easiest way to install:** give Claude Code the link to this page and say "install this skill for me". The steps below are what it will do.

1. Download this folder and copy it to `~/.claude/weekly-scans/`.
2. Copy the two files in `commands/` to `~/.claude/commands/`.
3. Restart Claude Code and run `/lit-scan`. It checks what is missing and walks you through the rest, one step at a time, including writing your topics and sources for you from a short interview.

## What is in the folder

| Path | What it is |
|---|---|
| `commands/lit-scan.md`, `commands/ai-tools-scan.md` | The two skills |
| `scripts/lit_scan_fetch.py` | Fetches journals (Crossref), preprints (arXiv, SocArXiv), Bluesky and recent papers (Semantic Scholar) in one command |
| `scripts/scan_seen.py` | Keeps the list of items already sent, so nothing repeats |
| `config/lit-scan/` | Your topics, sources, priorities and relevance screen |
| `config/ai-tools-scan/sources.yaml` | Your workflow steps and where to look for AI news |
| `config/x_pass.yaml` | Optional weekly X search, off by default |

## Running it every week

Ask Claude to schedule `/ai-tools-scan` and `/lit-scan` weekly. Scheduled runs only fire while the Claude app is open and the computer is awake.

## What it sends where

The scans search the web with the topics and search terms in your settings files. They never send your data, your participants or your notes to any search or outside service.
