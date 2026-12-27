# What `tools/verify_all.py` refuses

`tests/test_verify_table.py` reads this table, builds each case in an empty folder, runs the command and requires the
exit code and the word shown. CI runs that test.

| Case | Exit code | It prints |
|---|---|---|
| nothing changed | 0 | `1 files OK` |
| a listed file changed by one byte | 1 | `MISMATCH` |
| a listed file rewritten with other line endings | 1 | `MISMATCH` |
| a listed file deleted | 1 | `MISSING` |
| a data file that no sums file lists | 1 | `UNLISTED` |
| a folder with nothing to check | 1 | `NOTHING CHECKED` |

Not caught: a file and its hash changed together, and an added Markdown file without a hash.
