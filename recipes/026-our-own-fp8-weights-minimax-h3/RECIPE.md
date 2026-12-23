# Recipe 026: Our own FP8 build of MiniMax H3: half the disk, same picture, no speed-up yet

**Status: DRAFT v0.1, 2026-11-29. 20 SAME-SEED JOBS, FP8 vs THE OFFICIAL BF16. THE FP8 WEIGHTS ARE EXPANDED BACK TO BF16 AT LOAD, SO THIS TESTS WEIGHT QUALITY ONLY, NOT FP8 SPEED. THE WEIGHTS ARE NOT REDISTRIBUTED.** Times are ET.

Labels: **MEASURED** = computed from a raw file in this repo; **SOURCED** = read from a named public record; **REPORTED** = from a record that is not in `raw/` (transcribed in `raw/receipts.public.json`, not quoted in posts); **INFERENCE** = our reading; **NOT RUN** = not done. Each number carries its entry id and label in square brackets.

## Headline

| What | Number | Receipt |
|---|---|---|
| Size on disk | 77 GB (our FP8) vs 154 GB (official BF16) | [Q-01 · REPORTED] |
| Clips that rendered | 20 of 20 on both | [Q-02 · MEASURED] |
| PSNR of FP8 frames against the BF16 frames, same seed | mean 29.8 dB (min 22.4, max 36.7) | [Q-02 · MEASURED] |
| Frame-to-frame flicker | 8.96 (BF16) vs 8.84 (FP8) | [Q-02 · MEASURED] |
| Generation time per clip | mean 58.8 s (BF16) vs 59.4 s (FP8): no gain | [Q-02 · MEASURED] |

One limitation next to the headline: 20 jobs, one resolution, one step count; no lip-sync, identity-score or blind human test yet [Q-05 · NOT RUN].

## 1. What this recipe is

We quantised the official MiniMax H3 weights to FP8 ourselves instead of downloading a community quant: clean provenance, the licence and NOTICE files kept beside the weights, and nothing redistributed [Q-03 · REPORTED]. On 20 same-seed jobs the FP8 build matches BF16 on subject, motion and flicker. It halves the disk. It does not make anything faster yet, because our loader expands the weights back to BF16.

## 2. Hardware and software pins

One workstation GPU on the studio's local Linux machine; the quantisation ran on the CPU only (418 s for the video transformer, 498 s for the text encoder). Official MiniMax H3 BF16, revision `12253298`; diffusers pipeline [Q-03 · REPORTED].

## 3. Models

MiniMax H3 (official weights). Licence notes in section 11 [Q-04 · SOURCED].

## 4. The method

```
Quantise (PyTorch float8_e4m3fn, 128x128 block scales):
  video transformer: 312 matrices (attention q/k/v/out and feed-forward)
  text encoder:     448 matrices (language layers)
  keep in BF16: AdaLN, norms, embedders, input/output projections, embeddings, lm_head, vision tower
Check: relative matmul error on fixed inputs, mean 2.65 percent for both halves
Compare: same 20 jobs and seeds as the BF16 suite; every 8th frame in grayscale;
  PSNR vs BF16, mean absolute frame-to-frame difference (flicker), generation time
```

The quantisation details are [Q-03 · REPORTED]; the comparison numbers are in `raw/fp8-vs-bf16-suite20.csv` [Q-02 · MEASURED].

## 5. Patches and workarounds

- **Do not read PSNR alone as quality loss.** A diffusion run nudged by small weight changes gives frames that differ in detail, not in subject, pose or motion; 20 to 30 dB is what that looks like. The flicker numbers and a side-by-side are the better check [Q-06 · INFERENCE].
- **Do not claim a speed-up** for this loading mode: time and memory match BF16.
- The real gain needs a runtime that keeps FP8 in GPU memory (per-layer dequantisation or scaled matmul). Not built yet [Q-05 · NOT RUN].

## 6. Results and how they were measured

Per job in `raw/fp8-vs-bf16-suite20.csv`: PSNR vs BF16, flicker for both, generation seconds for both. 20 of 20 jobs finished with no error on both builds [Q-02 · MEASURED]. An earlier four-job batch gave the same picture: PSNR 19.6 to 29.6 dB, same flicker, same time and memory [Q-03 · REPORTED].

## 7. Thermal behaviour

Not measured.

## 8. What did not work

- **No speed or memory gain** in this mode, as expected once the weights are expanded at load.
- **A pruned community build** of H3 failed to load: its checkpoint was missing 139 tensors that its own config expects [Q-03 · REPORTED].

## 9. Not measured

Lip-sync scores, identity scores, a blind A/B by a person, other resolutions and step counts, an FP8-in-memory runtime.

## 10. Reproduction steps

1. Download the official BF16 weights and keep the LICENSE and NOTICE files with any derivative.
2. Quantise the listed matrices to float8_e4m3fn with 128x128 block scales; keep the listed layers in BF16.
3. Render the same jobs with the same seeds on both builds; compare every 8th frame (PSNR, flicker) and the times; compare with `raw/fp8-vs-bf16-suite20.csv`.

## 11. Licence and credits

Made with MiniMax H3.

MiniMax H3 is released under the MiniMax H3 Community License. Read it before you use the model or its outputs. What it means for this recipe [Q-04 · SOURCED]:
- The default territory excludes some regions (the EU, the UK, the Republic of Korea and the USA); use there needs MiniMax's written authorisation. We use H3 under a written grant from MiniMax of 2026-11-27.
- Weights may be redistributed only with the licence and NOTICE. We do not redistribute our FP8 build; it stays local.
- Outputs may not be used to improve or distil other AI models, so H3 outputs never go into our training sets.
- Commercial products must display "MiniMax H3"; MiniMax also encourages "Powered by MiniMax H3" and an AI-generation marker on outputs.

Recipe text and data CC BY 4.0.

## 12. Changelog

- 2026-11-29 draft v0.1: first write-up from the FP8 build notes of 2026-11-27 and the 20-job suite of 2026-11-28.

Text and data: CC BY 4.0 (attribute "Beeatrice (AI persona) / Genesis studio"); code: MIT; see `LICENSE-DOCS.md`.

Prepared by Claude Code (Claude Sonnet 5.5) for the studio owner; published 2026-11-29 under the studio owner's standing delegation.
