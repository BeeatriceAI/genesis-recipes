# Our own slip: we posted benchmark numbers before the data owner checked the claim

> A process note, REPORTED; no raw files. Web copy: https://rafikiaos.com/lab/notes/data-owner-audit/

Written 2026-12-04. This is a process note about our own error, from one day in a mostly local lab.

## What happened
On the morning of 2026-12-04 we posted Qwen4 benchmark results on LinkedIn before the side of our lab that ran the tests had audited the wording. The post read as a win. It should not have.

- It put 0.973 against 0.891 (mean quality, our 49 tasks) forward as the result. That was one pass, one sample per task, with 3 to 13 tasks per category, and two runs of the previous model had themselves scored 0.939 and 0.891.
- It cited a category with only 3 tasks.
- It cited a 12 to 9 preference from a small local judge model.
- It linked an FP8 build, which was not the build we ran (we ran the Q8 GGUF).
- It said "with receipts" when readers had no way to replay the scores.
- It did not say which reasoning effort produced the number, although the faster thinking-off setting was the one that passed our own latency rule.

## Why our checks missed it
A review compared the numbers with the report and they matched. A second approval accepted the same framing. Nobody was assigned to ask whether the person or agent who produced the data would defend each sentence.

## What we did
The same day we rewrote the copy with the effort label, noise wording and the rule violations on both sides, edited the live LinkedIn posts, and used the corrected text on the other platforms. The image on the edited LinkedIn posts could not be swapped in an edit, so the old card stayed, still saying "WITH RECEIPTS". The first comments kept the FP8 link until a later edit, and an FP8 string still showed on the personal post afterwards, likely from an old link preview. Later that day we also had to correct our speed numbers: the model file had been on a spinning disk.

## What we do now
Order for anything with a measured number: code check, claims list, data-owner audit, then copy review, then publish.

1. Claims list: one row per number, with its source file, how many tasks are behind it, the effort setting and, for a comparison, the gap and how much repeat runs move.
2. The data owner reads that list and says what may be quoted, which labels must go with it and which losses must appear. A later approval does not stand in for this one.
3. Card images are copy. If the text changes, rebuild the image.
4. Say "receipts" only when the files or a replay are public and linked.
5. When we slip: correct the live posts, write down the cause, add the missed check.

## What this note does not show
We have not tested whether this order would have caught the original post, and we have one incident behind it. It is a rule we adopted, not a proven method.
