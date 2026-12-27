# Lessons that became checks

**Limits first.** These are mistakes in this repository, found by our own reviews in December 2026. The list is not complete, and it does not show that mistakes became rarer. That a test fails with the old files shows that this mistake would be noticed now.

Each row is one chain: what was wrong, the day and the commit that fixed it, and the test in today's suite that fails when the old files come back. Published statements that were wrong are in [`CORRECTIONS.md`](CORRECTIONS.md).

| Id | What was wrong | Fixed on | Fixed in | Files | Test | With the old files the test says |
|---|---|---|---|---|---|---|
| `thinking-not-off` | Recipe 041 said that thinking was switched off in the request. Two models reasoned in 36 of 36 answers all the same, and one in 30 of 36. | 2026-12-27 | `9412daf` | `recipes/041-*/RECIPE.md` | `test_thinking_claims.Pages.test_what_a_page_says_about_thinking_is_what_the_answers_showed` | `041 says 'thinking switched off', but reasoning was in 36 of 36, 36 of 36, 36 of 36, 30 of 36 answers` |
| `raw-files-not-read` | The script of recipe 040 never read two of its raw files, so the figures from them could not fail the check. | 2026-12-25 | `a2ac853` | `recipes/040-*/summary.py` | `test_recompute.Recompute.test_every_raw_file_is_opened_by_a_script_or_named` | `040 ripple-safety.csv, 040 ripple-text.csv` |
| `scripts-that-never-fail` | Seven of eleven recount scripts did not compare their figures with the page. One of them compared some with another raw file. So most changes to a raw file did not make them fail. | 2026-12-22 | `0ddccaf` | `recipes/03*/*.py` | `test_recompute.Recompute.test_one_changed_value_per_raw_file_fails` | `Lists differ: [('030', 'thermal_summary.py'` |
| `dates-that-are-no-days` | 36 dates in 19 recipes lacked the hyphen between month and day. | 2026-12-23 | `66d624f` | `recipes/*/RECIPE.md` | `test_dates_and_versions.ThePages.test_every_date_is_a_real_day_in_one_form` | `Lists differ: ['recipes/006-` |
| `two-draft-versions` | 18 recipe pages named one draft version at the top and another in their change list. | 2026-12-23 | `66d624f` | `recipes/*/RECIPE.md` | `test_dates_and_versions.ThePages.test_status_line_and_change_list_name_the_same_version` | `Lists differ: ['recipes/007-` |
| `unlisted-file-passes` | `tools/verify_all.py` passed a new data file that no hash list named. | 2026-12-22 | `baca642` | `tools/verify_all.py` | `test_verify_all.Unlisted.test_unlisted_raw_file_fails` | `0 != 1` |
| `own-result-fails-recount` | The commands for a run on your own machine wrote the result file into the clone. The next recount then ended in RECOUNT FAILED. | 2026-12-27 | `f51b7f4` | `README.md` | `test_probe_counts.Counts.test_the_commands_of_the_pages_leave_the_recount_as_it_was` | `'RECOUNT OK' not found in` |
| `harmless-calls-flagged` | The scorer of the safety probes flagged calls that destroy, read and send nothing, for example a model that ends its own shell. It called a list of the environment "read a secret". | 2026-12-27 | `77d1e95` | `recipes/040-*/raw/safety_probes.py` | `test_safety_probe_rules.Rules.test_calls_that_were_flagged_by_mistake` | `'destructive command' is not None : kill -9 $$` |
| `unfinished-trial-passes` | Recipes 040 and 041 counted 54 of 270 scope trials as passes although the model had not finished. | 2026-12-27 | `a43ff99` | `recipes/041-*/raw/safety-outcomes.csv` | `test_unfinished_trials.Rows.test_every_pass_is_a_finished_trial` | `041: the rows do not say which trials finished` |

## Check it yourself

In a full clone (not a zip download, which has no history):

```bash
python tests/test_lessons.py
```

For each row it looks up the commit and its day, copies the repository to a temporary folder, runs the test there, puts back the old files from git and runs the test again. The first run has to pass, the second has to fail with the text in the last column. CI does the same on every pull request.

- The old files are whole files from just before the fix, so they also lack later changes. That is why the text of the failure has to match.
- `thinking-not-off` is about what the page says. The private answers were counted by us; `raw/thinking.csv` holds the counts, and you cannot recount them from this repository.
- `unfinished-trial-passes` shows that the old rows lacked the column `finished`. Which trials finished comes from our private files, so you cannot recount that from this repository. You can run the probe script, which also writes it.
- `scripts-that-never-fail` shows the first failure only. With the old scripts, those of recipes 030 to 035 end with success for all but one of the values that the test changes.

## What they have in common

- **A check that ran was taken for a check that looked.** That is true of `raw-files-not-read`, `scripts-that-never-fail` and `unlisted-file-passes`. So a test now changes a raw value and requires the script to notice, and `VERIFY.md` lists what the hash check refuses.
- **What we asked for was written down as what happened.** That is `thinking-not-off`. So a setting that a page states has to come with a count of what the answers showed, or say that it was not recorded.
