# Progress bar

Every submodule uses the same progress bar. The reference build is My Digital Space 1.1: markup and CSS in `src/a_head.html`, logic in `src/e_flow.js`.

## What the student sees

- It sits in the top-left corner.
- It has one slim bar per stage, with no numbers or dots inside the bars.
  - Done stages: half accent.
  - Current stage: wider, full accent.
  - Locked stages: faint.
- A caption sits underneath: `N of 7 · Stage name`, in sentence case.
- On screens under 760 px the bar is smaller, with the same parts.
- It is hidden while a teacher clip plays. It sits behind full-screen panels such as the tablet.
- The Mission Check is the last bar.

## What it does

| Tap on | Result |
| --- | --- |
| A stage already reached | Goes back to that stage. |
| The current stage | Nothing. |
| A locked stage | Nothing. It is marked `aria-disabled`. |

- The student can go back, never ahead of the furthest stage reached in this play.
- Going back reloads the page into that stage in the same play:
  - same `play_id`;
  - no second `submodule_started`;
  - no title screen;
  - a new `session_id`, `submodule_loaded` and `stage_reached` for that stage.
- Going back saves nothing. The furthest stage is not stored; only the Mission Check pass saves.
- Dev mode (`?dev`) can jump to any stage.

## Accessibility

- Each bar is a button. Its label reads "Back to stage 3, name", "Stage 5, name, locked" or "Stage 4, name, now".
- The caption is `aria-live="polite"`, so a stage change is announced.

## Code

| Piece | Where |
| --- | --- |
| `<nav id="steps">`, `#stepList`, `#stepName` | `a_head.html` |
| `S.furthest`, updated in `setStage(i)` | `d_engine.js` |
| `canJump(i)`, `renderSteps()`, `jumpTo(n)` | `e_flow.js` |
| The back-jump URL `#back-N-furthest-replay-playId` | `e_flow.js`, read in `startGame(n, back)` |

Copy these from the reference build unchanged. Change only the stage names, which come from `submodule.json`.
