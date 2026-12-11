---
description: "Review your working folders one slice of about 500 files at a time, move junk and superseded versions to a dated holding folder (never deletes), and list the calls that need you. Use when you want to tidy or clean up files or a named folder."
---

# /file-tidy: file maintenance, one slice every two weeks

Reviews your working folders a slice at a time (about 500 files a run), so every folder gets a full review over a few months without one big run. It makes the clear calls itself, and nothing it does is permanent: files it judges no longer needed are moved to a dated holding folder, never deleted. The calls that need you come as one numbered list in chat.

Made by Saskia Wright for the AI Qualitatively field log (aiqualitatively.com).

## Before first use

**Easiest way to install:** give Claude Code the link to this page and say "install this skill for me". The steps below are what it will do.

This skill needs to know which folders are yours before it touches anything.

1. Copy this file to `~/.claude/commands/`.
2. Run `/file-tidy`. The first run does the setup below and moves nothing.
3. To run it on a schedule, ask Claude to schedule `/file-tidy` on the 1st and 15th of each month. Scheduled runs only fire while the Claude app is open and the computer is awake.

## First run: guided setup

If `~/.claude/file-tidy-state.json` does not exist, do this before anything else, one question at a time:

1. Ask which top-level folders hold their working files (for example `~/Dropbox`, `~/Documents`, or both). List the top level of each.
2. Go through that list with them and sort every folder into one of three groups. Show your guess for each and ask for a yes or corrections:
   - **Mine (act):** they are the main user. Junk and superseded versions may be moved to holding.
   - **Other people's (skip):** shared folders someone else runs. Never read, move or comment on these.
   - **Ask:** list what you would do and wait. Never act alone here.
3. Ask whether any folders hold research data (recordings, transcripts, consent forms, field notes). Add them to the never-move list below for this user.
4. Write the three groups and the never-move additions into the state file, show it, and ask for a yes.
5. Stop. The first real review happens on the next run.

On every later run, re-list the top level. Any folder not in the state file is new: treat it as "ask" and name it in the report.

## The one rule

This skill never deletes anything. Not with `rm`, not to the Trash, not through an API. A file it judges no longer needed is moved to a dated holding folder on the same storage, and the move is logged with the reason. Putting a file back is one move.

## Never move, in any folder

- Recordings, transcripts, interview summaries, field notes, consent forms, ethics-board documents, and any folder the user named in setup
- Anything changed in the last 14 days
- Anything inside a git repository, an Obsidian vault (`.obsidian` at its root), a virtual environment, or `node_modules`
- A file with an open lock beside it (`~$name.docx`, `.~lock`)
- A file from one storage service into another
- Signed or official documents: offer letters, contracts, receipts, visa and immigration papers, grant submissions as sent

## Step 1: find what to look at

Read the state file for `last_run` and the rotation: which slices have been reviewed and when.

Each run takes one slice, about 500 files, and stops there:

- Take the next "mine" folder in the rotation. If it holds 500 files or fewer, the whole folder is in the slice, and so are the folders after it until the slice reaches about 500 files.
- If it holds more, the slice is its next unreviewed subfolder, or several small ones. Record where the run stopped so the next one carries on from there.
- When every folder has been through once, start again. On later passes a slice is only the files added or changed since it was last reviewed.
- A folder where nothing has changed since its last review is skipped and does not use up the run.
- Skip any file or suggestion listed under `decided` in the state file. It has already been answered.
- If the user names a folder (`/file-tidy <folder>`), that folder goes next.

A folder that is a reference library (mostly PDFs of articles and books) gets duplicates removed and nothing else.

List files one folder at a time, with a time limit on the command, and skip `.git`, `node_modules`, virtual environments and the holding folder.

**Cloud folders.** In Dropbox, Box, OneDrive or iCloud folders, many files are online-only placeholders, and opening one downloads it, which can take several seconds per file. Judge from name, size and date first, and open a file only when that does not settle it.

## Step 2: judge each file

Open the file when the name alone does not settle it. Sort it into one of four outcomes.

**Junk, move to holding.** Zero-byte files. Byte-identical duplicates in the same project (confirm with `cmp` or matching hashes; keep the one in the more sensible place). Sync leftovers: "(conflicted copy)", "Copy of", " (1)" beside an identical original. Temp and export debris: `.tmp`, `~` backups, stray `.log`, a leftover zip beside its extracted folder.

**Superseded version, move to holding.** Only when the newer version is found and confirmed: open both, and check that the newer one carries the older one's content forward. A later date or a higher version number in the name is a lead, not proof. If the older file holds anything the newer one dropped (a section, comments, tracked changes, data), it is not superseded. Leave it and list it under "unsure".

**Misfiled, suggest a refile.** A file that still matters but sits in the wrong place. Propose a destination that already exists. Do not move it.

**Fine, or unsure: leave it.** A file being old is not a reason. If the call is not clear after reading it, leave it in place and put it on the "unsure" list with one line on what made it doubtful.

## Step 3: move

Holding folder: `_Holding/YYYY-MM/` at the top of the same storage, then the file's original path. Keeping the original path makes putting a file back obvious and stops name clashes.

Moves use one explicit `mv` per file, each echoing a confirmation. If a move is refused or fails, do not retry another way. Leave the file and list it under "could not move".

After each batch, append to `MOVED.md` inside that month's holding folder, one line per file:

```
<original path> | <junk or superseded> | <reason, and the newer file's path if superseded>
```

## Step 4: report in chat

Short enough to read in a minute.

1. One line: which slice was reviewed, files looked at, moved to holding, and how far through the rotation it is.
2. **Judgment calls**, one numbered list covering refiles and files it was unsure about, most useful first. Up to 20 while a slice is on its first review, up to 5 on later passes. One line each: what the file is, where it is, what you recommend and why. The user answers with numbers ("do 1 to 8, keep 9, no to 12"). Make the approved moves, log them, and record every answer under `decided`.
3. **Ask folders and new folders**, one line each, only when the rotation reaches one or a new one appears.
4. **Holding folders older than three months**, with size. These are the only candidates for real deletion, and only the user deletes them.

On a scheduled run with nobody there, do steps 1 to 3 in full, including the moves, then print the report and stop.

## Step 5: save state

Write the state file: `last_run`, the three folder groups, each slice reviewed with its date, where the rotation stands, judgment calls carried over, and `decided`. Write nothing else: no index, no summary file.

## Putting a file back

Read `MOVED.md` in the month's holding folder, move the file from holding to the original path on that line, and strike the line.
