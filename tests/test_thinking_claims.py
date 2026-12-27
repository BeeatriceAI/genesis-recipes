"""What a recipe says about thinking must match what the answers showed.

A request can ask a model not to think, and the model can do it anyway. `raw/thinking.csv` counts, per model, how many
answers held reasoning. Two rules for each recipe page:

- A page that says thinking was off, or on, needs that file, or the words of NOT_RECORDED.
- With the file, every row of it is on the page. The page may say "thinking off" only if no answer to a request with
  thinking off held reasoning, and "thinking on" only if some model reasoned in every answer.

Not checked: other wordings ("low effort", "did not think"), the name of a setting ("the thinking-off setting"), server flags in code blocks, whether the counts are right (the private rows
are not here), and reasoning that a server hides or puts into the answer text."""
import csv
import glob
import os
import re
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SAYS = r"(?i)\b%s(?:\s+mode)?(?:\s+(?:was|is|were))?(?:\s+(?:switched|turned|set))?(?:\s+to|:)?\s+(?:%s)\b"
NOT_RECORDED = "whether the model reasoned was not recorded"


def text_of(page):
    return re.sub(r"(?s)```.*?```", "", page)


def row_on_page(r):
    tokens = "0" if r["reasoning_tokens"] == "0" else "{:,} of {:,} ({})".format(
        int(r["reasoning_tokens"]), int(r["output_tokens"]), r["reasoning_token_count"])
    return "| %s | %s | %s of %s | %s |" % (r["model"], r["thinking_in_request"], r["answers_with_reasoning"], r["answers"], tokens)


def problems(page, rows):
    page = text_of(page)
    off, on = (re.findall(SAYS % words, page) for words in (("(?:thinking|reasoning)", "off|disabled"), ("thinking", "on|enabled")))
    if rows is None:
        return ["says %r and has no raw/thinking.csv" % s for s in off + on if NOT_RECORDED not in page]
    found = ["not on the page: " + row_on_page(r) for r in rows if row_on_page(r) not in page]
    anyway = ["%s of %s" % (r["answers_with_reasoning"], r["answers"]) for r in rows
              if r["thinking_in_request"] == "off" and int(r["answers_with_reasoning"])]
    if off and anyway:
        found.insert(0, "says %r, but reasoning was in %s answers" % (off[0], ", ".join(anyway)))
    if on and not any(r["answers_with_reasoning"] == r["answers"] for r in rows):
        found.append("says %r, but no model reasoned in every answer" % on[0])
    return found


def recipes():
    for folder in sorted(glob.glob(os.path.join(ROOT, "recipes", "*", ""))):
        table = os.path.join(folder, "raw", "thinking.csv")
        rows = None
        if os.path.exists(table):
            with open(table, encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
        text = ""
        for name in ("RECIPE.md", "RESULTS.md"):
            if os.path.exists(os.path.join(folder, name)):
                with open(os.path.join(folder, name), encoding="utf-8") as f:
                    text += f.read() + "\n"
        yield os.path.basename(os.path.dirname(folder))[:3], text, rows


class Pages(unittest.TestCase):
    def test_what_a_page_says_about_thinking_is_what_the_answers_showed(self):
        found = ["%s %s" % (n, p) for n, text, rows in recipes() for p in problems(text, rows)]
        self.assertFalse(found, "; ".join(found))


class TheCheckItself(unittest.TestCase):
    ROW = {"model": "M", "thinking_in_request": "off", "answers": "36", "answers_with_reasoning": "36",
           "reasoning_tokens": "1200", "output_tokens": "2000", "reasoning_token_count": "estimated"}
    LINE = "\n| M | off | 36 of 36 | 1,200 of 2,000 (estimated) |\n"

    def test_the_old_sentence_fails_and_the_new_one_passes(self):
        old = "36 text tasks from a private 52-task suite, thinking switched off in the request, output caps 4x normal."
        self.assertEqual(problems(old, None), ["says 'thinking switched off' and has no raw/thinking.csv"])
        self.assertEqual(problems(old + self.LINE, [self.ROW]), ["says 'thinking switched off', but reasoning was in 36 of 36 answers"])
        self.assertEqual(problems("The request asked for no thinking." + self.LINE, [self.ROW]), [])

    def test_other_cases(self):
        quiet = dict(self.ROW, answers_with_reasoning="0", reasoning_tokens="0")
        line = "\n| M | off | 0 of 36 | 0 |\n"
        self.assertEqual(problems("Thinking off." + line, [quiet]), [])
        self.assertEqual(len(problems("Thinking off.", [quiet])), 1)                       # the count is not on the page
        self.assertEqual(len(problems("It ran with thinking on." + line, [quiet])), 1)
        self.assertEqual(problems("Thinking mode off; %s." % NOT_RECORDED, None), [])
        self.assertEqual(problems("```\nthinking off\n```", None), [])
        for words in ("thinking was set to off", "thinking mode off", "Thinking turned off", "thinking: off",
                      "thinking disabled", "reasoning switched off", "thinking switched\noff"):
            self.assertEqual(len(problems(words, None)), 1, words)


if __name__ == "__main__":
    unittest.main()
