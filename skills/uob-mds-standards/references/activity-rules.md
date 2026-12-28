# Activity rules

The rules every practice activity in every My Digital Space submodule follows. Players are 10 to 16.

The Mission Check is not an activity. It follows [integration.md](integration.md).

## 1. What an activity is

- A short task the student does with their hands: drag, sort, tap, scan, match, fix, choose.
- It practises one idea from the lesson just before it.
- It changes something in the world when it is done: a lamp turns on, a bridge segment appears, a station upgrades.

## 2. Length and size

| Rule | Limit |
| --- | --- |
| Time to finish | 1 to 3 minutes |
| Items or rounds | 3 to 8 |
| Decisions on screen at once | 1 (at most 3 options for it) |
| Words on screen at the busiest moment | about 20 |
| Instruction before playing | 1 line, under 12 words |
| Feedback text after an answer | 1 sentence, under 15 words |

## 3. Flow

1. **Set-up:** Bunny says one line about why this matters.
2. **Show how:** one instruction line plus a 2-second demo (a ghost hand or pulsing target). The full "How to play" card is optional and stays one line.
3. **Play:** one item or round at a time, with visible progress ("3 of 6").
4. **Finish:** the world changes, and Bunny says one line.
5. Back to the story.

## 4. Feedback

- **Right:** the object snaps into place, glows, and makes a sound if sound is on. One short line at most.
- **Wrong:** the object shakes and returns, so the student can try again at once. One short line that gives a clue, not the answer.
- **More detail:** behind an optional "Why?" button, never shown automatically.
- After 2 wrong tries on the same item, Bunny gives a stronger hint. Never reveal the answer automatically.

## 5. Fairness

- Practice only: no score, no stars, no timer, no lives. Retries are free and unlimited.
- Activities are never reported to the platform as results. Only the Mission Check is.
- A safer choice (more private, checked first) is never marked wrong.
- Wrong options are believable. Avoid joke options that give the answer away.
- The question never contains the answer word.

## 6. Access

- Every drag has a tap alternative: tap the item, then tap the place.
- Everything works with a keyboard, with a visible focus ring.
- Tap targets are at least 44 px.
- Status is never colour only: always add an icon or a word.
- It works at 375 px wide (phone portrait) as well as desktop.

## 7. Content

- All people, messages, records and links are fictional. Links are inert `.example` text.
- App and product names are generic, never real brands.
- Every line of text lives in `src/b_content.js`.
- Text the team wrote itself, not from the brief, is marked DRAFT until it is approved.

## 8. Before calling an activity done

- [ ] It plays through with `?dev` at 1894×816 and 375×812 with no console errors.
- [ ] Words on screen at the busiest moment are about 20 or fewer.
- [ ] It works with tap only and with a keyboard only.
- [ ] A wrong answer can be retried at once.
- [ ] The world changes when the activity is done.
