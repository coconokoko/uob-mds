# Changelog

Each entry records a decision checkpoint: what the standard says now, and why. Newest first.

## 0.8.0 · 2026-12-29

- **Bunny model:** new skill `uob-mds-bunny` with the rigged 3D mascot, 17 animations, face controls, a viewer and an animation for each dialogue mood, including `Talk` and `Sad`. *Why:* every submodule's dialogue should use the same Bunny.
- **Bunny citizens:** an adult and a child in the same skill, with mitten hands, Bunny's face controls six outfit colours each, and 12 of its 17 animations. *Why:* the people Bunny meets should look like the same family without being mistaken for the mascot.
- **Not yet set:** lip sync matched to the words, and whether the portrait is live 3D or images.

## 0.7.0 · 2026-12-28

- **Main planet prototype:** added to `uob-mds-3d-environment` under `assets/main-planet-prototype/`, with its own readme. Five modules (Guardian Lighthouse, AI Satellite, Creative Beacon, Innovation Factory, Future Orbital Ring) are built one by one on the planet. *Why:* teams can see the planet style applied to the main world, not only in the style sandbox.

## 0.6.0 · 2026-12-28

- **Teams:** removed the empty `uob-mds-ui` slot; each team now adds its own skill folder. Teams work on a branch and open a pull request; only the owner merges into `main`. Merged the 3D team's `3d-art-direction` branch (0.5.0). *Why:* `main` auto-updates to everyone, so one person checks what goes live.

## 0.5.0 · 2026-12-28

- **3D art direction:** `uob-mds-3d-environment` is now written, from the My Digital Space 2027 planet style study. It covers terrain, water, grass, trees, buildings, clouds, sky, haze, light and 12 palettes, and lists what was tried and removed. The sandbox page is included as the source of truth. *Why:* every module's scenery should share one look.
- **Not yet set:** whether existing worlds move to this style, interiors, characters and props, one palette per module or per game, and phone settings.

## 0.4.0 · 2026-12-28

- **Skill names:** `edu-game-standards` → `uob-mds-standards`, `edu-game-ui` → `uob-mds-ui`, `edu-game-3d-environment` → `uob-mds-3d-environment`. *Why:* every name starts with the project name.

## 0.3.0 · 2026-12-28

- **Name:** plugin and marketplace renamed to `uob-mds`. Install with `uob-mds@uob-mds`. Skill names are unchanged. *Why:* one name that matches the repo.

## 0.2.0 · 2026-12-28

- **Packaging:** now a Claude Code plugin with one skill per team. Added empty `edu-game-ui` (UI team) and `edu-game-3d-environment` (3D team) skills. *Why:* teams work in different places and need one private repo to install from and update.

## 0.1.0 · 2026-12-24

First release, collected from My Digital Space submodules 1.1, 1.2, 4.1, 4.2, 4.3 and 5.1.

- **Integration:** passing the Mission Check is the only save point. It is always the last stage, retries are immediate and every attempt is reported. On a pass, the results card offers Exit and Continue, with no separate finish screen. Event names and payloads are at `events_version` 1. *Why:* one simple rule for the backend team, and nothing to lose by leaving after the pass.
- **Progress bar:** one bar per stage in the top left, with going back to stages already reached. Going back saves nothing. *Why:* students can revisit a lesson without a second save path. Standardised from 1.1 into 1.2 on 2026-12-23.
- **Activities:** about 20 words on screen at most, one decision at a time, visual feedback with at most one sentence, and "Why?" for the longer reason. A one-line instruction plus a demo replaces the full How to play card. *Why:* Sze's feedback on 2026-12-24 that the activities had too much text and didn't feel like games for 10 to 16 year olds.
- **Dialogue:** one visual-novel box with speakers `bunny`, `you`, `sys` and NPCs; guide moods; a typewriter effect. The 3D guide stays hidden. *Why:* one consistent voice and no walking around to talk.
- **Camera:** named `POSES` with a subject width `w`, `goPose` and `poseNow`, re-fitting to the screen shape, and a dev pose menu. *Why:* every shot stays framed on phones and desktop.
- **Lead submodule:** the first submodule of each module owns the shared files. The others follow it, copying its changes forward and checking its version before any work. *Why:* a model or engine fix in the first submodule reaches the whole module.
- **World:** one world per module, and each submodule opens on the previous ending (the lighthouse in Module 1; the bridge growing through 4.1 to 5.1). *Why:* the student sees their progress in the world.
- **Teacher Link:** a hologram watch shows clips of 60 seconds or less, with labelled placeholders until footage arrives.
- **Not yet set:** UI visual style and 3D art direction.
