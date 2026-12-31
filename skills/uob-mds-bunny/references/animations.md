# Animations and face controls

## Dialogue moods

The moods come from `uob-mds-standards`, references/dialogue.md. This mapping is a suggestion, still to be approved.

| Mood | Animation |
| --- | --- |
| `talk` (default) | `Talk` while the line types on, then `Idle` while it waits for the tap |
| `happy` | `Cheer`; `FistPump` for a smaller win |
| `think` | `Curious` |
| `sad` | `Sad` |

## All animations

All of them loop. The citizens have all but `Count`, `OK`, `Peek`, `Leap` and `FistPump`.

| Animation | Length | Good for |
| --- | --- | --- |
| `Idle` | 8 s | Waiting, listening |
| `Talk` | 4 s | Speaking: the mouth moves in syllables, with small nods and one hand explaining |
| `Sad` | 4 s | Bad news, a mistake: a sigh, head and ears down, a glance away |
| `Wave` | 3 s | Greeting, goodbye |
| `Curious` | 4 s | Questions, thinking |
| `OK` | 3 s | Yes, confirmed |
| `Cheer` | 1.2 s | Good news |
| `FistPump` | 2.4 s | A small win |
| `Jump` | 1.4 s | Excitement |
| `Leap` | 2 s | Celebration |
| `Surprised` | 2.6 s | Unexpected news |
| `Determined` | 3 s | Encouragement, before a challenge: the fist goes up, then hits down in front with a wink |
| `Count` | 5 s | Steps, lists of up to five |
| `Peek` | 4 s | Entrance from behind the ledge model |
| `Walk` | 4 s | Four step cycles of 1 s |
| `Run` | 2.4 s | Four step cycles of 0.6 s |
| `TPose` | 1 s | Rigging reference |

## Face controls

Morph targets on `UOB_Bunny_Face`, from 0 to 1. Left and right are Bunny's own.

| Control | Effect |
| --- | --- |
| `Mouth_Open` | Opens the smile |
| `Mouth_O`, `Mouth_Wide` | A round and a wide open mouth, for talking |
| `Sleep_L`, `Sleep_R` | Closes an eye; both together make a blink |
| `Wink_L`, `Wink_R` | Curved, happy closed eye; both together make happy eyes |
| `Look_L`, `Look_R`, `Look_U`, `Look_D` | Moves the eyes |
| `Eyes_Wide`, `Eyes_Tall` | Squash and stretch |
| `Surprised`, `Determined`, `Curious`, `Sad` | Whole expressions |
| `Determined_Wink` | `Determined` with the right eye winking |

- Don't combine `Sleep_*` or `Wink_*` with `Determined`, `Determined_Wink`, `Curious` or `Sad`: the eye shapes clash.
- The three mouth controls are drawn from the smile. Don't combine them with `Sad`, `Surprised`, `Determined`, `Determined_Wink` or `Curious`.
- Expressions change in 0.4 s with an exponential ease-in-out. A blink takes 0.2 s to close and 0.2 s to open.

## Talking with your own timing

`Talk` loops a fixed rhythm. To match the typewriter instead, play `Idle` and drive the mouth yourself, for example opening it on each new character and letting it close over 0.1 s:

```js
mouth = Math.max(0, mouth - delta * 10);           // closes in 0.1 s
// on each typed character that is a letter: mouth = 0.8
face.morphTargetInfluences[face.morphTargetDictionary.Mouth_Open] = mouth;
```

## In three.js

```js
const { scene: bunny, animations } = await new GLTFLoader().loadAsync('UOB_Bunny.glb');
const mixer = new THREE.AnimationMixer(bunny);
mixer.clipAction(THREE.AnimationClip.findByName(animations, 'Idle')).play();
const face = bunny.getObjectByName('UOB_Bunny_Face');

// every frame: animations also drive the face, so set your own values after the update
mixer.update(delta);
face.morphTargetInfluences[face.morphTargetDictionary.Mouth_Open] = amount;
```

The GLB holds ordinary materials. For the cel shading, copy the materials in [viewer.html](../assets/viewer.html).

## Viewer

From the `assets` folder, then open http://localhost:8000/viewer.html. It loads three.js and fonts from the internet.

```bash
python3 -m http.server 8000
```

## Rebuilding

Needs Blender's Python module (`bpy`, last run with 5.3.1). It also writes `UOB_Bunny.fbx`, which is left out of this repository because of its size.

```bash
python3 build_bunny.py
```
