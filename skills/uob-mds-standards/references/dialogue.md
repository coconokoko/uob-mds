# Dialogue

All talking uses one visual-novel dialogue box at the bottom of the screen. The guide character (Bunny in My Digital Space) does not walk around the 3D world to talk; it speaks through a portrait in the box.

## The box

- A portrait on the left, a name plate, the text, and one button (default label: "Continue").
- The text types on at 2 characters every 24 ms. A first tap finishes the line, and a second tap moves on.
- The button takes focus, so Enter or Space moves on.
- With reduced motion turned on, the full line shows at once.
- The box slides out when the conversation ends, unless the call keeps it open.

## Speakers (`who`)

| `who` | Name plate | Look |
| --- | --- | --- |
| `bunny` (default) | Guide's name | Guide portrait with moods |
| `you` | "You" | The student's own lines, with the student's portrait and the box style flipped |
| `sys` | "Message" | System notice, no portrait |
| an NPC key, such as `builder` | NPC name | Name tag in the NPC's colour, no portrait |

Add an NPC by adding its key and name to `WHO` and its colour to the CSS.

## Guide moods

The portrait has moods set with `data-mood`: `talk` (default), `happy` (with a small pop), `sad` and `think`. Gestures map to moods (`cheer`→happy, `think`→think, `sad`→sad, `point`→talk), and each returns to `talk` after it plays.

## Calls

```js
await say(['Line one.', 'Line two.'], { who: 'bunny', cta: 'Let’s go', hint: 'Tap to continue', keep: false });
bubble('Short line with no button');   // a passing line during play
bubbleOff();
```

- `cta` relabels the button on the last line only.
- `keep: true` leaves the box open for the next call.

## Writing rules

- **One idea per line, under about 20 words.** Split anything longer into two lines.
- At most 3 to 4 lines in a row, then something happens on screen (camera, object, activity).
- Before an activity, one line on why it matters. After it, one line of reaction.
- The guide may use exclamation marks and a warm voice. Interface labels may not.
- `you` lines are short, natural student reactions. Never put the lesson in the student's mouth.
- No baby talk, slang that dates quickly, or sarcasm.
- Every line lives in `src/b_content.js`, grouped by stage (`s1`, `s2`, …). Lines quoted from the brief stay word for word. Lines written for the build are marked `DRAFT`.
