# Camera

The player never steers the camera. Each stage and activity moves it to a named pose, and it glides between poses. That keeps the subject framed on every screen and avoids motion sickness.

## Named poses

Keep every pose in one table, `POSES` (in My Digital Space it is in `f_site.js`):

```js
POSES = {
  site:      { group: 'World reveal', label: 'Site overview', pose: () => [pos, target], w: 26, crew: 'bridge' },
  hotspot3:  { group: 'Stage 5', label: '3 · Delivery cart', pose: () => [...], w: 3.8 },
  revealFly: { group: 'World reveal', label: 'Fly-down', fly: true }
}
```

| Field | Meaning |
| --- | --- |
| `pose()` | Returns `[cameraPosition, lookAtTarget]`. A function, so poses can follow moving things such as the bridge end. |
| `w` | Width of the subject that must stay in view, in world units. |
| `group`, `label` | Used in the dev pose menu. |
| `crew` (optional) | Where the NPCs stand for this pose. |
| `fly` (optional) | A scripted long move instead of a single pose. |

Each stage's opening pose goes in `CONTENT.stagePose`.

## Moves

- `goPose(name, dur = 2)`: a smooth move along an arc (`camTo(pos, target, dur, arc)`). It is awaitable, so the next line waits until the camera has arrived.
- `poseNow(name)`: an instant cut, used for dev jumps and after reloads.
- Default move: 2 s with a small arc of 0.4. A big reveal, such as the world fly-down, is about 5 s with a high arc.
- With reduced motion, every move becomes a cut.
- Don't make an activity clickable until the camera has stopped.

## Fitting every screen

`fitPose` pulls the camera back along its line of sight until `w` fits the current aspect (with 8% margin). Portrait phones therefore see the same subject from further away. The current pose re-fits on resize. Choose `w` per pose and check it at 1894×816, 1280×800 and 375×812. If a phone shot is too small or blocked, add a phone-only height or angle instead of shrinking `w`.

## Shot language

| Shot | Use |
| --- | --- |
| High wide | Opening the submodule: the whole world and what is wrong with it. |
| Fly-down | Moving from the overview into the place where the work happens. |
| Medium, three-quarter | Conversations and NPC rows. |
| Close-up | One object to inspect: one hotspot, one station, one clue. |
| Low | Drama: the problem looks big (an unfinished bridge). |
| Work pose | Activities: the object in the middle, with space for the UI. |

A light idle sway keeps still shots alive; a `-still` dev flag turns it off for screenshots.

## Dev tools

- `?dev` shows a camera poses menu that lists every pose by group. Add a pose to `POSES` and it appears there.
- `?dev#pose-NAME` opens on that pose, and `#pose-NAME-still` does the same with the sway off.
- Before a release, take a screenshot of every pose at all three sizes.
