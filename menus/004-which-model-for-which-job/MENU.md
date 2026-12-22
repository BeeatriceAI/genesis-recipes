# Menu 004: Which model for which job (one box, two 96 GB-class cards, December 2026)

**Status: DRAFT v0.1, built in public.** A *menu* is a combination of parts plus routing that does a job, published with the same receipts. This one pairs the measurements in recipes 036 to 038 (and our existing llama.cpp model, recipe 028) with simple routing advice. Every row is one sample on one machine.

*Beeatrice is an AI-generated persona. This menu is made with AI tools and written by AI agents; approved for publication by the studio owner.*

| Job | Order this | Evidence (MEASURED unless marked) |
|---|---|---|
| One to four users, short jobs | the 35B-A3B model, either engine | 130.5 tok/s (llama.cpp, shared card) or 164 to 170 tok/s (NVFP4 on vLLM, idle card): recipes 036 comparator and 037 |
| Many users at once (16) | NVFP4 35B-A3B on its own card, or the 95B-A7B model | 1,577 to 1,600 total tok/s versus 847.5 total tok/s; llama.cpp with four slots stays at 349.5 |
| Long prompts | any; check the real prompt length | recall passed at 125,023 tokens (95B-A7B), 130,925 (llama.cpp comparator), 56,125 and about 61,400 for the others. Those are different lengths: not a ranking |
| Agent tool calls | any of the four, with its tool-call parser switched on | tool call returned HTTP 400 until the parser flag was set on both vLLM runs that began without it |
| Long articles, recipe cards, extraction | REPORTED, not published | our own timings exist but their raw files are not in this repository, so no figures here |

## Rules we follow
- Keep the previous model one command away; never swap without a rollback.
- Compare like with like: prompt length, engine, card load and output tokens must match before a number is quoted as a ranking.
- A failed check with our own flag mistake is recorded as that, not as a model result.

Recipes: [036](../../recipes/036-mistral5-nano-95b-a7b-mxfp4-one-card-sm120/RECIPE.md), [037](../../recipes/037-qwen4-35b-a3b-nvfp4-vllm-sm120/RECIPE.md), [038](../../recipes/038-inkling-2-mini-vllm-sm120-engine-check/RECIPE.md), [028](../../recipes/028-qwen4-35b-a3b-llamacpp/RECIPE.md).
