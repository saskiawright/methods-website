---
description: "Run a research project's grant search: refresh opportunities by angle, verify every deadline on the funder's own page, keep a tracker, profile chosen funders and settle the pitch with you before drafting. Use when you want to find or pursue grants for a project."
---

# /grant-scan: grant portfolio pipeline

A repeatable way to run a research project's grant search: refresh the list of opportunities, update the tracker, choose targets with you, profile each funder, settle the pitch for each one, and hand off to drafting. It is a pre-filter and a scaffold, not an autopilot. It stops at every decision that is yours.

Made by Saskia Wright for the AI Qualitatively field log (aiqualitatively.com).

## Before first use

**Easiest way to install:** give Claude Code the link to this page and say "install this skill for me". The steps below are what it will do.

This skill needs three things that do not come with the download:

1. **A grants folder** for the project, anywhere on your computer.
2. **A project profile**: what the project has to offer (people, data, relationships, methods, theory) and the two to four ways it could be pitched.
3. **A tracker file** listing the funders you already know about.

You do not have to write these by hand. Copy this file to `~/.claude/commands/`, run `/grant-scan`, and it builds all three with you.

## First run: guided setup

If `~/.claude/grant-scan-state.json` does not exist, no grants folder has been named yet. Do this one step at a time, waiting for an answer at each:

1. Ask where the grants folder should live. Create nothing until they answer. Then create it with two empty subfolders, `Funder_Profiles/` and `_archive/`.
2. **Build the project profile by interview.** Ask, in turn: what the project is in two sentences; who is on it and who could be the lead applicant at which institution; what data and access it has that others do not; what methods it uses; what it argues. Then propose two to four **angles** (distinct ways to pitch the same project to different kinds of funder) and, for each, the kinds of funder and the search words that go with it. Write `Project_Profile.md` and show it for a yes.
3. Ask for any funders already known, applied to, or ruled out, with deadlines if they know them. Write `grants_tracker.md` with four sections: AWARDED, SUBMITTED, SCOPING, OPTIONS.
4. Ask whether past proposals, pitches or concept notes exist, and where. Record the paths in the profile under "Existing material".
5. Record the folder path in `~/.claude/grant-scan-state.json` and carry on to Phase 1.

## Usage

```
/grant-scan              # Run the full pipeline from the top
/grant-scan --refresh    # Phases 0 to 4 only: re-scan opportunities, update the tracker, stop
/grant-scan --target X   # Resume at Phase 5 for a chosen funder
```

## Design rules (DO NOT VIOLATE)

1. **Ingredients, not a fixed project.** The project is a pantry of resources that can be assembled into different angles. Never judge a funder against one fixed description and stamp it "weak fit". Ask which angle fits this funder, then assemble. The profile enables the search; it never narrows it.
2. **Verify deadlines with the funder, never an aggregator.** A deadline may enter the tracker only if confirmed on the funder's own page or in direct communication from the funder. Grant listing sites are leads, not truth; their dates are often wrong.
3. **Don't repeat research.** Before researching a funder, check the `Funder_Profiles/` folder. Refresh an existing profile; only research funders with none.
4. **Never choose targets or angles for the user.** Which grants to pursue (Phase 4) and the angle for each (Phase 6) are their calls. Present options and a recommendation, then STOP.
5. **Reuse existing material.** Past pitches, concept notes and proposals are the substance. Adapt them; don't rebuild.
6. **Archive, don't delete.** Superseded files move to `_archive/` inside the grants folder.
7. **No identifiable research data in any grant document.**

---

## Phase 0: Load context

Read the grants folder path from `~/.claude/grant-scan-state.json`, then `Project_Profile.md`, `grants_tracker.md`, and every file in `Funder_Profiles/`. Stop and say so if either of the first two is missing.

## Phase 1: Scan for opportunities, by angle

For each angle's funder types and search words, find live opportunities by web search. Skip any funder that already has a profile (refresh those instead). For each, capture: funder, program, award size, who is eligible to lead, and which angle or angles it fits. Internal university funds and rolling programs count.

## Phase 2: Verify deadlines (rule 2)

For every candidate, open the funder's own site and confirm the deadline there. Mark anything you cannot confirm "UNVERIFIED: confirm with funder". Never carry an aggregator's date into the tracker.

## Phase 3: Update the tracker

Add a dated block to `grants_tracker.md`: new opportunities tagged by angle, verified deadlines, funders that turned out to be closed, eligibility notes.

## Phase 4: Present the shortlist, then STOP (rule 4)

A shortlist sorted by deadline. For each: angle, verified deadline, award, who would lead, how much work the application is, and one line on fit. Give an honest recommendation, including what to skip and why. **Then stop and let the user choose.** Do not go on without their picks.

## Phase 5: Funder profiles for the chosen targets (rule 3)

For each chosen funder, refresh its profile or research and write one in `Funder_Profiles/`: who they are, what they say they want, who and what they have funded recently, award sizes, how applications are judged, and an honest verdict on fit for each angle. Where a funder has several overlapping programs, research the difference so the right one is chosen.

## Phase 6: Settle the angle for each target, then STOP (rule 4)

Brief the user on the funder and discuss the specific angle: which resources to assemble, what claim carries the weight, how it differs from the project's other applications. This is a conversation, not a delivery. When they confirm, write an "Angle (agreed <date>)" block into the funder's profile and add the application under SCOPING in `grants_tracker.md` with deadline, one-line angle, components and lead applicant.

## Phase 7: Draft

Only after the angle is agreed: draft from the agreed angle and the existing material. A personal statement in the applicant's own name is theirs to write; help shape it, do not write it for them.

---

## What this does NOT do

- Does not choose which grants to pursue, or their angle.
- Does not trust aggregator deadlines or invent links.
- Does not re-research a funder that already has a profile.
- Does not draft before the angle is agreed.
- Does not delete files.
