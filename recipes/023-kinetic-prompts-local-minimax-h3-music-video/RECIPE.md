# Recipe 023: Kinetic music-video shots on a local MiniMax H3: describe the action, not the camera label

**Status: DRAFT v0.1, 2026-11-29. ONE A/B ROUND: 4 SHOTS x 4 VARIANTS, ONE SEED PER VARIANT. THE MOTION NUMBER IS A FRAME-DIFFERENCE PROXY, NOT A QUALITY SCORE. NOBODY HAS RATED THE CLIPS IN MOTION YET.** Times are ET.

Labels: **MEASURED** = computed from a raw file in this repo; **SOURCED** = read from a named public record; **REPORTED** = from a record that is not in `raw/` (transcribed in `raw/receipts.public.json`, not quoted in posts); **INFERENCE** = our reading; **NOT RUN** = not done. Each number carries its entry id and label in square brackets.

## Headline

| What | Number | Receipt |
|---|---|---|
| Static shots whose motion prompt was only the camera label ("Static Shot, small amplitude, slow speed") | mean frame difference 1.4 (character) and 2.6 (performance) | [K-01 · MEASURED] |
| Same two shots with a kinetic prompt (what the subject does, plus camera verbs) | 10.1 (character) and 19.3 (performance) | [K-01 · MEASURED] |
| Same two shots with first+last frame (the last frame taken from a different scene) | 13.5 (character) and 22.5 (performance) | [K-01 · MEASURED] |
| All four shots, kinetic prompt / first+last frame | 10.1 to 19.3 / 13.5 to 22.5 | [K-01 · MEASURED] |
| 2x retime with frame interpolation, no new generation | 1.5 to 1.9 times the baseline number, and no new events in the shot | [K-01 · MEASURED] [K-03 · INFERENCE] |

One limitation next to the headline: one seed per variant on four shots of one song. The frame-difference number measures how much the pixels change, not whether the shot is good.

## 1. What this recipe is

Our first local MiniMax H3 music video read as slow. The cause was in our planner, not the model: it sent H3 only the camera label as the motion prompt, so most shots had no subject action at all [K-02 · REPORTED]. Rewriting the prompt to say what the subject does (and how far and how fast the camera moves) multiplied the motion number by about 7 on both static shots (1.4 to 10.1 and 2.6 to 19.3) [K-01 · MEASURED].

## 2. Hardware and software pins

Run on the studio's local Linux workstation, one GPU, official MiniMax H3 weights (FL2VA task, revision `12253298`), 8 sampling steps, 24 fps output [K-04 · REPORTED]. H3 refused clips under 5.0 s: a 60 to 80 frame test raised an error on all 4 jobs [K-02 · REPORTED]. Heat and wall-clock time were not recorded for this A/B.

## 3. Models

MiniMax H3 (MiniMax H3 Community License; used under a written grant for our territory; see recipe 026 for the licence notes) [K-05 · SOURCED].

## 4. The method

```
For each shot, render four variants from the same still and seed:
  a  baseline: the planner's camera label as the motion prompt
  b  kinetic prompt: one strong subject action that crosses the frame, plus camera verbs,
     with H3's own phrase "with large amplitude at fast speed"; strip tame words ("gently", "slowly")
  c  first + last frame: same still as the first frame, a last frame from a different composition
  e  post only: variant a retimed 2x with frame interpolation (no new generation)
Score each clip: mean absolute luma difference between consecutive frames (0-255 scale),
its 95th percentile, and the same value per second.
```

## 5. Patches and workarounds

What we folded into our music-video workflow after this A/B (INFERENCE from one round, not yet re-measured) [K-03 · INFERENCE]:
- Every shot prompt names a subject action; a planner warning fires on any shot without an action verb.
- First+last-frame "impact" transitions on about 15 to 20 percent of shots, not all of them: in variant c the middle frames can lose the face and the clip turns into a scene transition.
- No post speed-up or interpolation as an energy lever. It makes the same slow move quicker.
- Clips stay at 5.0 s or more (the model's floor).

## 6. Results and how they were measured

Mean frame difference per variant (a / e / b / c), from `raw/kinetic-ab-metrics.csv` [K-01 · MEASURED]:

| Shot | a label only | e 2x retime | b kinetic prompt | c first+last |
|---|---|---|---|---|
| whale (wide, camera move already in the label) | 11.9 | 17.5 | 15.7 | 20.2 |
| character (static) | 1.4 | 2.5 | 10.1 | 13.5 |
| wide | 6.7 | 10.3 | 18.4 | 17.7 |
| performance (static) | 2.6 | 4.8 | 19.3 | 22.5 |

Variant c scored highest in 3 of 4 shots; on the wide shot b was higher (18.4 vs 17.7). The whale baseline was already high because its label carried "large amplitude, fast speed"; we did not test that phrase alone [K-03 · INFERENCE].

## 7. Thermal behaviour

Not measured.

## 8. What did not work

- **Shorter clips.** H3 will not generate under 5.0 s, so "cut the action window" is not available as a lever [K-02 · REPORTED].
- **Interpolation as energy.** Variant e raises the number by repeating the same move faster; nothing new happens in the shot.
- **Reference-to-video with a fast motion reference.** It ran out of memory in 7 of 8 jobs; the one clip re-composed the scene [K-02 · REPORTED].

## 9. Not measured

Human ratings; more than one seed; which part of the kinetic prompt matters (action vs camera wording vs the amplitude phrase); opposing subject/camera motion; parallax foreground objects; step count vs motion.

## 10. Reproduction steps

1. Pick four shots: one wide with a camera move, one static character, one wide, one performance.
2. Render variants a, b and c with the same still and seed; make e by retiming a with frame interpolation.
3. Compute the mean absolute luma difference between consecutive grayscale frames for every clip; compare with `raw/kinetic-ab-metrics.csv`.

## 11. Licence and credits

Recipe text and data CC BY 4.0. Made with MiniMax H3. MiniMax H3 is under its own community licence; H3 outputs are kept out of every training set, as that licence requires.

## 12. Changelog

- 2026-11-29 draft v0.1: first write-up from the kinetic A/B metrics and verdict of 2026-11-29.

Text and data: CC BY 4.0 (attribute "Beeatrice (AI persona) / Genesis studio"); code: MIT; see `LICENSE-DOCS.md`.

Prepared by Claude Code (Claude Sonnet 5.5) for the studio owner; published 2026-11-29 under the studio owner's standing delegation.
