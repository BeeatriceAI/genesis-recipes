# Recipe 025: Local full-video watch QC with a served open-weight model

**Status: DRAFT v0.1, 2026-11-29. ONE BASELINE RUN ON ONE 195 s MUSIC VIDEO. THE WATCH SCRIPT IS NOT PUBLISHED; THE NOTES ARE ONE MODEL'S READING, NOT A HUMAN REVIEW.** Times are ET.

Labels: **MEASURED** = computed from a raw file in this repo; **SOURCED** = read from a named public record; **REPORTED** = from a record that is not in `raw/` (transcribed in `raw/receipts.public.json`, not quoted in posts); **INFERENCE** = our reading; **NOT RUN** = not done. Each number carries its entry id and label in square brackets.

## Headline

| What | Number | Receipt |
|---|---|---|
| Video watched end to end | 195 s, in 12 overlapping windows of 20 s (16 s stride, 4 s overlap) | [W-01 · MEASURED] |
| Wall time for the whole watch | 313.1 s, about 1.6 s per second of video | [W-01 · MEASURED] |
| Tokens per window (prompt + answer) | 2,974 to 3,600 | [W-01 · MEASURED] |
| Windows the model marked "not fluid" | 11 of 12 | [W-01 · MEASURED] |
| Timestamped notes | 100, tagged identity 15, continuity 28, fluidity 9, beat 10, pause 7, other 31 | [W-01 · MEASURED] |

One limitation next to the headline: one video, one run, one model; we have not measured how often its notes are right.

## 1. What this recipe is

Frame strips cannot see flow. A cut can pass a 9-frames-per-clip check and still play as burst, pause, burst (recipe 024). So we added a QC step that watches the whole video, on our own machine, with an open-weight vision-language model served on our own workstation. The script cuts the video into overlapping windows, sends each window to the model with one fixed question, and gets JSON back: timestamped notes, each tagged with a kind, an overall line, and a yes/no "fluid" verdict [W-02 · REPORTED].

## 2. Hardware and software pins

The model is served on the studio's local Linux workstation; the token counts in the receipt come from the server's usage fields. The model's identity is not recorded in the receipt, so we do not name it here [W-02 · REPORTED].

## 3. Models

One served open-weight vision-language model (not named: see section 2). The cloud full-video watch we compared it with was Gemini.

## 4. The method

```
for start in 0, 16, 32, ... (20 s windows, 4 s overlap so no event falls between two windows):
    send the window [start, start + 20 s] to the model
    ask (our paraphrase, matching the fields in the receipt): "Watch this window. Return JSON: notes[{t, kind, note}], overall, fluid (true/false).
          kinds: identity, continuity, fluidity, beat, pause, other"
    keep wall time and token usage per window as the receipt
merge the windows; any window with fluid=false, or any 'pause' or 'identity' note, sends the cut back
```

## 5. Patches and workarounds

- **Overlap the windows.** A freeze that straddles a boundary is otherwise seen by neither window.
- **Force a schema.** Free text is hard to gate; a fixed list of note kinds and a boolean make the step a gate.
- **Keep the per-window receipt** (start, duration, wall time, tokens). It is what `raw/watch-windows.csv` is.

## 6. Results and how they were measured

From `raw/watch-windows.csv` (counts only; the note text describes unreleased footage and is not published) [W-01 · MEASURED]. The slowest windows took 42.7 s and 51.2 s and were the ones with the most notes (17 and 13). The local model and the cloud watch agreed that the cut does not flow; the cloud watch put the dead time at about 43 s (recipe 024) [W-03 · REPORTED]. We have not checked note by note whether the two agree.

## 7. Thermal behaviour

Not measured.

## 8. What did not work

- **Frame strips as the only video QC.** They passed clips that play badly in sequence.
- Nothing yet: this is the first run. We will add failures here as we find them.

## 9. Not measured

Precision and recall of the notes against a human watch; how well the timestamps line up; other models; audio (this watch is picture only); cost per minute at other resolutions.

## 10. Reproduction steps (draft: the script is not published)

1. Serve an open-weight vision-language model that accepts video or many frames per request.
2. Cut your video into 20 s windows with 4 s overlap.
3. Send each window with the prompt in section 4; save the JSON, wall time and token usage.
4. Gate on fluid=false and on 'pause' or 'identity' notes; compare with a human watch.

## 11. Licence and credits

Recipe text and data CC BY 4.0. The watched video was made with MiniMax H3.

## 12. Changelog

- 2026-11-29 draft v0.1: first write-up from the baseline watch of 2026-11-29.

Text and data: CC BY 4.0 (attribute "Beeatrice (AI persona) / Genesis studio"); code: MIT; see `LICENSE-DOCS.md`.

Prepared by Claude Code (Claude Sonnet 5.5) for the studio owner; published 2026-11-29 under the studio owner's standing delegation.
