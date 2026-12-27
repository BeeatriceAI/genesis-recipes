# What `tools/verify_all.py` refuses

`tests/test_verify_table.py` reads this table, builds each case in an empty folder, runs the command and requires the
exit code and the word shown. CI runs that test.

| Case | Exit code | It prints |
|---|---|---|
| nothing changed | 0 | `1 files OK` |
| a listed file changed by one byte | 1 | `MISMATCH` |
| a listed file rewritten with other line endings | 1 | `MISMATCH` |
| a listed file deleted | 1 | `MISSING` |
| a CSV file that no sums file lists, in `raw/` | 1 | `UNLISTED` |
| the same file in `docs/`, or at the top of the repository | 1 | `UNLISTED` |
| the same file in a `__pycache__` folder | 1 | `UNLISTED` |
| a CSV file with a name like `SHA256SUMS.csv` | 1 | `UNLISTED` |
| a script that no sums file lists, in `recipes/` | 1 | `UNLISTED` |
| a script that no sums file lists, in `tools/` | 0 | `1 files OK` |
| a Markdown file that no sums file lists | 0 | `1 files OK` |
| data files in a Python environment or a folder like `.cache` at the top | 0 | `1 files OK` |
| a folder with nothing to check | 1 | `NOTHING CHECKED` |

`UNLISTED` has two rules. In `recipes/`, `menus/`, `raw/` and `charts/` every file must be listed, except Markdown,
compiled Python files (`.pyc`) and the hash lists themselves. In the rest of the repository only data files must be listed, known by their ending: `.csv`, `.tsv`, `.json`, `.jsonl`,
`.ndjson`, `.txt`, `.log`, `.xml`, `.parquet`, `.xlsx`, `.gz` and `.zip`.

Not caught: a file and its hash changed together; an added Markdown file without a hash; and, outside those four folders,
an added file with another ending, or one in a folder whose name starts with a dot or in a Python environment.

The check is meant for a clean clone. Files that you add yourself are reported too, for example a downloaded model folder,
a `node_modules` folder or a coverage report.
