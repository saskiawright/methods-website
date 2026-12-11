---
description: "Monthly check of your Claude setup (instructions, memory, skills, settings, scheduled tasks) and how you used it: applies purely mechanical fixes and gives you a numbered list of proposed edits. Use when you want to tidy or audit your Claude setup."
---

# /context-tidy: monthly check of how Claude is set up and used

Once a month, reads your whole Claude setup (your instructions file, memory, skills, settings, scheduled tasks) and a summary of how you actually used it, fixes the purely mechanical problems, and hands you a numbered list of proposed edits to say yes or no to.

Made by Saskia Wright for the AI Qualitatively field log (aiqualitatively.com).

## Before first use

**Easiest way to install:** give Claude Code the link to this page and say "install this skill for me". The steps below are what it will do.

1. Copy this file to `~/.claude/commands/`.
2. It works without further setup on a standard Claude Code install, where everything lives under `~/.claude/`. If you keep your instructions, memory or skills somewhere else, tell it where on the first run.
3. Optional: an email connector, if you want the report emailed as well as printed in chat.
4. To run it on a schedule, ask Claude to schedule `/context-tidy` on the 1st of each month. Scheduled runs only fire while the Claude app is open and the computer is awake.

## First run: guided setup

If `~/.claude/context-tidy-state.json` does not exist:

1. Find the setup: `~/.claude/CLAUDE.md`, any rules files it loads, the memory folder and its index, `~/.claude/commands/`, `~/.claude/skills/`, `settings.json`, any hook scripts. List what you found and ask whether anything lives elsewhere.
2. Ask which parts of the instructions file must never be changed, even as a proposal applied later (for example rules about file access or private accounts). Record them as `protected`.
3. Ask whether the report should be emailed, and to which address.
4. Write the state file with those answers, then carry on with the run.

## What it may change on its own

Before changing anything, save a backup archive of the instructions file, rules, memory and commands to `~/.claude/backups/context-tidy-YYYY-MM-DD/`, and say where it is.

Then these fixes, and only these, without asking:

- Merge two memory files that state the same fact. Keep the fuller one, fold in anything the other adds, remove the other, fix the index.
- Repair the memory index: add a pointer for a memory file that has none, drop a pointer whose file is gone.
- Fix a file path in a memory, command or skill when the old path is dead and the new location is unambiguous (the file was moved, same name, one candidate).

Everything else is a proposal: any change to a rule in the instructions file, deleting a memory, rewording or retiring a command or skill, any change to hooks, permissions, plugins or scheduled tasks. Write each proposal as the exact edit (file, current text, new text) so a yes can be applied without another round.

Never, even as a mechanical fix: touch anything listed as `protected`; add or widen a permission; write names, quotes or other identifiable project content into the report, the state file or memory.

## Part 1: the setup

Read all of it. Look for:

- **Contradictions.** Two instructions that cannot both be followed. Quote both.
- **Stale facts.** A dated claim, path, tool name, person or project status that is no longer true. Check before saying so: does the path exist, is the tool still connected, does a later memory replace it.
- **Duplication.** The same rule stated in the instructions file and in memory, or in two memories. The instructions file wins; the memory goes.
- **Weight.** What loads into every session: word counts for the instructions file, the rules and the memory index, against last month's counts (on the first run there are none; just record them). Name anything loaded every session that only matters for one kind of task and could load on demand instead.
- **Commands and skills.** Two that do overlapping jobs. One that points at a retired tool or a dead path. One that has not been used in 90 days (from the usage counts Part 2 keeps in the state file).
- **Scheduled tasks.** Each one's last run against its schedule. A task that has missed runs or failed gets a line.
- **Permissions.** Exact duplicates, rules for one-off commands that will never recur, and rules broad enough to be worth a second look. Proposals only.

## Part 2: your habits

Claude Code keeps session transcripts in `~/.claude/projects/`, and they are large. Do not read them whole. Write a script in a scratch folder that walks the `.jsonl` files changed since `last_run` (on the first run, the last 90 days) and pulls, per session: project folder, start and end time, number of user turns, number of compactions, slash commands and skills used, and the text of user messages only. Count a skill both when the user typed it (a `<command-name>` tag) and when Claude called it (a `Skill` tool call); either alone undercounts. Run it with a time limit. Add each skill's count and last-used date to the state file, so the 90-day check in Part 1 has three months of history.

From that, look for:

- **Repeated corrections.** The same instruction given to Claude in three or more sessions ("shorter", "don't add", "I said draft"). Each one is a rule that is missing, buried or being ignored. Find out which, and propose the fix.
- **Session shape.** Sessions that ran through several compactions, or mixed unrelated projects.
- **Unused tools.** Skills never used this month, set beside tasks done by hand that one of them covers. Name the task and the skill.
- **Recurring manual work.** Something asked for in much the same words in three or more sessions that no skill covers. Propose a skill in one line; do not build it.

Report patterns, never content. A habit finding names the pattern, how many sessions showed it, and one concrete change. At most five.

## Part 3: new features

Check the Claude Code changelog (https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md) for the period since `last_run`. Pick at most five things worth adopting, each with what it would replace or change in this setup specifically. Skip anything already in use or already declined.

## The report

Print in chat, and email it if an address was set. No preamble, no closing summary.

1. **Fixed**: the mechanical fixes, one line each, and where the backup is.
2. **Proposed edits**, numbered, most valuable first, at most twelve. Each: one line saying what and why, then the exact edit.
3. **Habits**, numbered on, each with its one change.
4. **Worth adopting**, numbered on.
5. One line of weights: words loaded every session, this month against last.

The user answers with numbers ("do 2, 5, 7; never 4"). Apply the approved edits exactly as proposed. Record "never" items in the state file so they are not proposed again.

## State

`~/.claude/context-tidy-state.json`: `last_run`, the setup locations, `protected`, this month's word counts, each skill's use count and last-used date, the proposals declined, and the proposals still open. Open proposals carry forward once, marked as repeats, then drop.
