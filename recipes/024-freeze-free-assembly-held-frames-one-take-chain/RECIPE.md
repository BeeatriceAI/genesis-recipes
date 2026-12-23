# Recipe 024: Freeze-free assembly: find the held frames, then chain one take

**Status: DRAFT v0.1, 2026-11-29. FIELD NOTE FROM ONE MUSIC-VIDEO CUT (195 s, 24 GENERATED SHOTS). THE FINDING IS MEASURED; THE ONE-TAKE CHAIN IS THE FIX WE ARE RUNNING NEXT AND IS NOT YET MEASURED.** Times are ET.

Labels: **MEASURED** = computed from a raw file in this repo; **SOURCED** = read from a named public record; **REPORTED** = from a record that is not in `raw/` (transcribed in `raw/receipts.public.json`, not quoted in posts); **INFERENCE** = our reading; **NOT RUN** = not done. Each number carries its entry id and label in square brackets.

## Headline

| What | Number | Receipt |
|---|---|---|
| Shots whose generated clip (5.88 s) was shorter than its slot in the edit | 11 of 24 | [F-01 · MEASURED] |
| Time those shots spent held on their last frame | 33.5 s of a 195 s song, 17.2 percent of the runtime | [F-01 · MEASURED] |
| Shots that move more in the middle than in the first part of the clip | 19 of 24; median start/middle ratio 0.62 | [F-02 · MEASURED] |
| A cloud full-video watch of the same cut | 11 freeze or stutter events, about 43 s of dead video by the reader's estimate | [F-03 · REPORTED] |

One limitation next to the headline: one song, one cut, one render. The fix in section 5 has not been rendered and measured yet [F-04 · NOT RUN].

## 1. What this recipe is

A music video assembled from 5 to 6 second image-to-video clips can look like "burst, pause, burst, pause". Two things cause it, and both are visible in the receipts:

1. **Held last frames.** When a clip is shorter than its slot, the assembler holds the last frame to fill the gap. In our cut that was 11 shots and 33.5 s, about a sixth of the song [F-01 · MEASURED].
2. **Eased starts.** Each clip starts from a still and ramps up. In 19 of 24 shots the start of the clip moves less than its middle [F-02 · MEASURED]. Stitch those together and every cut restarts from near-stillness.

The studio owner's note on the cut said the same in plain words: too many short bursts with pauses in between [F-05 · REPORTED].

## 2. Hardware and software pins

Clips: MiniMax H3 image-to-video, 544x992, 141 frames per clip, local workstation. Assembly: ffmpeg, beat-length sub-cuts in the choruses, Lanczos upscale [F-06 · REPORTED].

## 3. Models

MiniMax H3 for the clips. The full-video watch in the headline was a cloud model (Gemini); the local full-video watch is recipe 025.

## 4. The method: find the freezes before anyone watches

```
1. Read the assembly receipt: for every shot, clip length vs slot length.
   Any slot longer than its clip is a held frame. Sum it and divide by the song length.
2. Compute a motion curve per clip (frame difference in 12 bins over the clip).
   Record head (start), mid and tail, and the time of peak motion.
3. Gate: held time > 0 s, or a clip whose head or tail is far below its mid, goes back to the edit.
```

`raw/held-last-frame.csv` lists the 11 held shots; `raw/motion-curves.csv` has the curve for all 24.

## 5. The fix: a one-take chain (NOT RUN yet)

What we are rendering next, from the owner's direction and the full-watch notes [F-04 · NOT RUN]:
- **Chain the takes:** clip k's last frame becomes clip k+1's first frame, so the motion continues instead of restarting.
- **Trim the eased head and the settling tail** of every clip; cut on motion, never on a still.
- **Never pad:** no last-frame holds and no reverse ping-pong to fill a slot. If a section needs 18 s, chain three takes.
- **Plan continuous sections** of 30 to 60 s with a camera that never stops, instead of 5 s islands.
- Re-run the held-time sum and the motion curves on the new cut, then a full-video watch.

## 6. Results and how they were measured

Held time comes from the assembler's own receipt (clip seconds vs slot seconds for each shot) [F-01 · MEASURED]. Motion curves: per clip, mean frame difference in 12 equal bins; head, mid and tail are the curve tool's start, middle and end segments. Median head 1.21, median mid 2.59, median tail 1.94; 7 of 24 shots stay below 1.0 through the middle (near-static) [F-02 · MEASURED].

## 7. Thermal behaviour

Not measured.

## 8. What did not work

- **Filling a slot with a held frame.** It is the freeze.
- **Recycling the same clips** across choruses to fill time; the full watch flagged it at once [F-03 · REPORTED].
- **Judging the cut from frame strips.** Strips cannot show flow; the burst-pause pattern only shows when the whole video is watched.

## 9. Not measured

The one-take chain itself; whether last-frame chaining drifts in identity over several links; the right trim lengths; how the result reads to viewers.

## 10. Reproduction steps

1. Log clip length and slot length for every shot in your assembler.
2. Sum `max(0, slot - clip)` and divide by the song length. Ours: 33.5 / 195 = 17.2 percent.
3. Compute a 12-bin frame-difference curve per clip and count clips whose head is below their mid.

## 11. Licence and credits

Recipe text and data CC BY 4.0. Made with MiniMax H3. H3 outputs are kept out of every training set, as its licence requires.

## 12. Changelog

- 2026-11-29 draft v0.1: first write-up from the assembly receipt, the motion curves and the full-watch notes of 2026-11-29.

Text and data: CC BY 4.0 (attribute "Beeatrice (AI persona) / Genesis studio"); code: MIT; see `LICENSE-DOCS.md`.

Prepared by Claude Code (Claude Sonnet 5.5) for the studio owner; published 2026-11-29 under the studio owner's standing delegation.
