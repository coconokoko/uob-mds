# Teacher Link (lesson clips)

Real teacher video is part of the story: the student raises a hologram watch, and the lesson plays on a floating screen in front of the current view.

## How it plays

1. The guide says one line to introduce the lesson.
2. The forearm rises into the bottom of the view, and a beam opens a hologram screen (about 1.1 s).
3. The clip plays inside the screen, with the teacher card (name, subject, portrait) the first time only.
4. The student presses Continue when it ends. The screen folds back into the watch.

The progress bar is hidden while a clip plays.

## Content

```js
lessons: {
  V01: [{ clip: 'v01-1.mp4', vref: 'V01 · clip 1', title: '...', summary: '...' }]
}
```

- Clips are 60 seconds or shorter, kept in `videos/`, and served with HTTP range requests.
- With no footage yet, set `clip: null` and the Teacher Link shows a labelled placeholder with `vref` and the text summary, so the student can still continue.
- A missing file shows "Video placeholder · clip not available" and never blocks the game.
- Captions are WebVTT, one file per clip, when required.

## Rules

- Don't play two clips in a row without a task or a world change between them.
- The teacher teaches; the guide doesn't repeat the lesson afterwards. One reaction line is enough.
- Introduce the teacher card once per module, not in every submodule.
