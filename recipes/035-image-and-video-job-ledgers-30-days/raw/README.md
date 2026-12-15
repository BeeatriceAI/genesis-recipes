# raw files for recipe 035

| File | What it is |
|---|---|
| `images-jobs.csv` | 10,501 image jobs: model, state, created and updated times (UTC), cancel flag, error class, generation, load and total seconds, size, steps. No prompts. |
| `images-by-day-state.csv` | the same jobs counted by created date and state. |
| `h3-clip-receipts.csv` | one row per generated video clip receipt: batch, job id, recipe, frames, steps, height, width, quantization, generation seconds, batch load seconds, peak VRAM (GiB), ffmpeg return code. |
| `media-api-jobs.csv` | 63 media-API jobs (speech, upscale, video). |
| `model_seconds_all_time.csv` | DERIVED by `../job_timings.py`. |

Redaction: artist and character names inside batch and job identifiers, and one voice-model name, were replaced by neutral labels (`artistA`, `ARTIST`, `ARTIST2`, `voice`). No other value changed.
