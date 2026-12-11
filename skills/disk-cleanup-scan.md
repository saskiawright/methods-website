---
description: "Weekly Mac storage check: clears caches that are always safe to clear, then gives you one numbered list of suggested deletions to veto. Use when your disk is full or you want to know what is taking up space. macOS only."
allowed-tools: Bash(df:*), Bash(du:*), Bash(find ~/Library/Caches:*), Bash(find ~/.cache:*), Bash(find ~/Downloads:*), Bash(find /Applications:*), Bash(npm cache clean:*), Bash(brew cleanup:*), Bash(ls ~/Downloads*), Bash(ls ~/Library*), Bash(unzip -l:*), Bash(tmutil listlocalsnapshots:*), Bash(tmutil thinlocalsnapshots:*), Bash(ls ~/Desktop*)
---

# /disk-cleanup-scan: weekly Mac storage check

For a Mac whose disk keeps filling up. Each week it clears the caches that are always safe to clear, then prints one numbered list of suggested deletions in chat so you can veto individual items, then deletes the rest. It never deletes your documents, your apps or anything in a synced folder on its own.

Made by Saskia Wright for the AI Qualitatively field log (aiqualitatively.com). macOS only.

## Before first use

**Easiest way to install:** give Claude Code the link to this page and say "install this skill for me". The steps below are what it will do.

1. Copy this file to `~/.claude/commands/`.
2. Run `/disk-cleanup-scan`. The first run asks three questions and deletes nothing but caches.
3. To run it on a schedule, ask Claude to schedule `/disk-cleanup-scan` every Monday. Scheduled runs only fire while the Claude app is open and the computer is awake. A scheduled run clears caches and prints the list, and deletes nothing else.

## First run: guided setup

If `~/.claude/disk-cleanup-state.json` does not exist, ask, one at a time:

1. **Which folders are synced or hold working files** (Dropbox, Box, OneDrive, iCloud Drive, a research data folder)? These go out of scope for good.
2. **Which apps must never be suggested for deletion**, however large (for example Word, a statistics package, a VPN client, a reference manager)?
3. **Do recordings or other research files ever land in Downloads?** If yes, ask where the proper copies live, so an audio or video file is checked against that location before it is ever suggested.

Write the answers to the state file and carry on.

## The interaction model

The deliverable is a numbered list in chat, in two parts:

- **Delete unless you say keep:** Downloads duplicates, installers, large stale downloads. The user says which numbers to keep ("keep 3, keep 7, delete the rest"), and you delete everything they did not veto.
- **Only if you say so:** large apps, app data, and Desktop files to move. Nothing here happens unless the user names the number.

- Do NOT ask for approval one item at a time. One list, one reply, then act.
- Do NOT pad the list with things you are not recommending. If you are deliberately leaving something off, say so in one closing sentence.
- Rank by size, biggest first, grouped in rough tiers. One line per item: path, size, a short reason.
- When the run is **unattended** (a scheduled run with nobody to reply), print the full list and delete **nothing** beyond Phase 2.

## Scope

**In scope (local paths only):** `~/Library/Caches`, `~/.cache`, npm and Homebrew caches, per-app data in `~/Library/Application Support` and `~/Library/Containers`, `~/Downloads`, large apps in `/Applications`, Time Machine local snapshots, stray files on the Desktop.

**Out of scope, never scan or touch:**
- Every folder named in setup question 1, and `~/.claude/` itself.
- Anything modified in the last 3 days, except installers and the Phase 2 caches.
- Browser profile folders (they hold passwords and bookmarks). Only a browser's `Cache` subfolders are safe, and only if asked.

## Phase 1: Baseline

```bash
df -k /System/Volumes/Data | tail -1 | awk '{printf "%.2f GB avail\n", $4/1048576}'
tmutil listlocalsnapshots /
```

Note the free space. `com.apple.TimeMachine.*` snapshots hold deleted files' space; Phase 2 clears them. `com.apple.os.update-*` entries are macOS's own and cannot be removed this way.

Also report the size of `~/.claude/projects` (Claude's saved session transcripts). Never delete anything there: it is the only record of past sessions.

## Phase 2: Auto-clear safe caches (no confirmation needed)

These are regenerable and hold no personal data.

```bash
find ~/Library/Caches -mindepth 1 -maxdepth 1 -exec rm -rf {} + 2>&1 | grep -v "Operation not permitted"
find ~/.cache -mindepth 1 -maxdepth 1 -exec rm -rf {} + 2>&1 | grep -v "Operation not permitted"
command -v npm >/dev/null && npm cache clean --force >/dev/null 2>&1
command -v brew >/dev/null && brew cleanup -s >/dev/null 2>&1
tmutil thinlocalsnapshots / 999999999999 4
```

Thinning removes only the on-Mac snapshots; real Time Machine backups on an external drive are untouched. "Operation not permitted" errors are expected. Ignore them, do not retry, do not use sudo. Re-run `df`. The difference is "freed automatically". This tier alone usually yields several GB, and caches grow back within the week, which is why a weekly run matters more than any one-off purge.

## Phase 3: Find review candidates

Report only at this stage.

**3a. Where the space actually is.** Start here, so the list is ranked by reality:

```bash
cd ~ && for d in Downloads Documents Desktop Movies Music Pictures; do [ -e "$d" ] && du -sh "$d" 2>/dev/null; done
du -sh /Applications 2>/dev/null
du -sh ~/Library/Application\ Support/* 2>/dev/null | grep -E '^\s*([0-9.]+G|[5-9][0-9][0-9]M)' | sort -rh | head -12
du -sh ~/Library/Containers/* 2>/dev/null | grep -E '^\s*([0-9.]+G|[5-9][0-9][0-9]M)' | sort -rh | head -12
```

Then drill into whatever came back large. Usual finds: old iTunes media, the Photos analysis cache (`com.apple.mediaanalysisd`), and per-app caches for music, video-call and dictation apps. Check a video-call app's folder for local recordings before suggesting it, and say when deleting app data will log the user out.

**3b. Extracted-archive duplicates in Downloads.** The highest-value, lowest-risk category. A `Foo.zip` sitting next to an extracted `Foo/` folder is a safe delete.

```bash
du -sh ~/Downloads/*/ 2>/dev/null | sort -rh | head -10
find ~/Downloads -maxdepth 1 -type f -size +50M -exec du -h {} \; 2>/dev/null | sort -rh | head -15
```

**3c. Installer leftovers**, whatever their age:

```bash
find ~/Downloads -maxdepth 1 -type f \( -iname "*.dmg" -o -iname "*.pkg" \) -exec du -h {} \; 2>/dev/null | sort -rh
```

**Check that the app is actually installed before suggesting its installer** (`find /Applications -maxdepth 1 -iname "*name*"`). If it is not installed, say so on that line and do not recommend deleting it. An installer downloaded today has probably not been used yet.

**3d. Large, stale files in Downloads**, over 15 MB and untouched for 30 days or more. Group by type. **Any audio or video file may be a research recording**: check it against the location given in setup before suggesting it, and say what you found.

**3e. Large apps**, over 500 MB, sorted by size. This is a size-sorted list with no claim about use. Present it as "flag any you don't use", and leave off every app named in setup.

**3f. Stray files on the Desktop.** For each loose file, suggest an existing folder to move it to, or deletion. Never create folders. If Documents or Desktop is synced to iCloud, `du` reports cloud-only files as 0 bytes: never call a file or folder empty from `du`; check with `ls -la`.

## Phase 4: Print the review list in chat, and wait

Numbered, biggest first, in tiers, with the two parts under their own headings ("Delete unless you say keep", "Only if you say so"). One line each: path, size in brackets, short reason. Close with one sentence naming what you left off and why. Then stop and let the user reply.

## Phase 5: Delete what survived review

Delete the "Delete unless you say keep" items the user did not veto, and act on only those "Only if you say so" items the user named.

- Write one explicit `rm -f "<full path>"` per line, each followed by an echo confirming it, so the transcript shows what happened.
- Apps owned by the system cannot be removed from the shell. When blocked, tell the user to drag the app to the Trash in Finder.
- Freed space will not match deleted bytes exactly. Sync services start pulling files down as soon as space appears.
- Re-run `df` at the end and report the honest before and after.

## Phase 6: Summary

Print: free space before and after Phase 2 (and after Phase 5 if anything was deleted), the full candidate list, what was vetoed, what was deleted, and anything blocked that needs the user in Finder. No report file is written.
