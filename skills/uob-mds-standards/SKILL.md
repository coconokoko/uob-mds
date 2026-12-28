---
name: uob-mds-standards
description: Standards for building 3D educational web games for students aged 10 to 16, split into modules and submodules (Three.js, plain JavaScript, a guide character, teacher clips, a final quiz checkpoint). Use when creating, extending or reviewing a submodule, an activity, dialogue, camera poses, the progress bar, the shared 3D world or the platform integration, so every submodule plays and integrates the same way.
---

# Educational 3D game standards

These standards come from **My Digital Space** (UOB), a learning game in which a guide character, Bunny, takes students through modules and submodules. Every submodule follows the same mechanics, so students learn the controls once and the platform integrates every submodule the same way.

## Core rules (always)

1. **Play first, read second.** About 20 words on screen at most, one decision at a time.
2. **Activities are practice.** No scores, timers or lives, and retries are free. Every drag has a tap alternative.
3. **The Mission Check is the checkpoint.** The final quiz is always the last stage, and passing it is the only save. Leaving earlier restarts the submodule at stage 1.
4. **One world per module.** Each submodule opens on the world as the last one left it, and moves its state forward.
5. **The camera is directed.** Named poses, smooth moves and a fit to every screen. The player never steers.
6. **One dialogue box.** The guide speaks through a portrait, one short idea per line.
7. **All wording in one file** (`src/b_content.js`). Text written for the build stays marked DRAFT until approved.
8. **Don't break the bridge.** Event names, payloads and save logic are fixed. See integration.

## Which reference to read

| Task | Read |
| --- | --- |
| Designing any stage or activity | [game-design-principles.md](references/game-design-principles.md), [activity-rules.md](references/activity-rules.md) |
| Writing dialogue or adding a speaker | [dialogue.md](references/dialogue.md) |
| Adding or fixing camera shots | [camera.md](references/camera.md) |
| Starting a new submodule, or changing the world | [world-and-modules.md](references/world-and-modules.md), [project-structure.md](references/project-structure.md) |
| Lesson videos | [teacher-link.md](references/teacher-link.md) |
| Quiz, saving, events, manifest | [integration.md](references/integration.md) |
| Stage progress bar | [progress-bar.md](references/progress-bar.md) |

## Starting a new submodule

1. Copy the previous submodule's folder in the same module, leaving out `index.html`.
2. Update `submodule.json`: id, version, `previous`, `next`, stages and quiz. See integration §3.
3. Set the opening world state to match the previous ending.
4. Write the stages in `e_flow.js` and the activities in an `f_*.js` file, following the activity rules.
5. Add the camera poses for each new stage to `POSES`.
6. Write the submodule's `CLAUDE.md`, pointing here.
7. Run the handover checklist in [project-structure.md](references/project-structure.md).

## Not covered yet

UI visual style and 3D art direction belong to the sibling skills `uob-mds-ui` and `uob-mds-3d-environment` in this plugin, owned by the UI and 3D teams. Until those are written, follow the light rules in world-and-modules (art style) and activity-rules (access).

## Keeping this skill current

When a decision changes a rule, update the reference file and add an entry to [CHANGELOG.md](../../CHANGELOG.md) with the date, what changed and why. Raise the version in `.claude-plugin/plugin.json` for every change, or installed copies will not update.
