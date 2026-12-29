# Introduction to Generative AI — a prompt notebook with criteria and risks

Six prompts for a fictional student-support assistant, each with what it is for, how its answer would be judged, what could go wrong, and what a bad answer looks like. It is paper work on purpose: nothing here calls a model, and nothing claims an output.

## What is in the box

| file | what it is |
| --- | --- |
| `prompts/prompts.json` | the six prompts with purpose, criteria, risks and a description of a bad answer |
| `prompts/evaluations.json` | the scoring sheet, empty on purpose until a person has judged a real answer |
| `src/check_prompts.py` | checks the notebook against the rules and renders it as a document |
| `src/evaluate.py` | scores prompts against a human's marks, and says plainly when nothing has been evaluated |
| `docs/notebook.md` | the rendered notebook, written by the checker |
| `tests/test_generative_ai.py` | 13 tests |

## Run it

```bash
python3 src/check_prompts.py --render   # check, print coverage, write docs/notebook.md
python3 src/evaluate.py                 # 0 of 6 evaluated, by design
```

Real output:

```
id   purpose                                                    criteria  risks
P1   Explain a course prerequisite in plain Arabic for a fir           3      2
P2   Turn a lecture summary into ten exam questions                    4      2
P3   Give feedback on a code snippet a student submitted               4      2
P4   Draft a polite reply to a student asking for a deadline           4      2
P5   Summarise a long forum thread into decisions and open q           4      2
P6   Explain an error message to a beginner without solving            4      2

RESULT: PASS - 6 prompts, every one with criteria, risks and a description of a bad answer
```

```
0 of 6 prompts have been evaluated. Nothing is claimed about model output, by design.
```

## Why there are no "results"

A prompt with no criteria is a wish. This project is the part before the run: decide what a good answer must contain, what could go wrong, and what a bad answer looks like, so that when someone does run it there is something to judge against. The evaluator reports `0 of 6` until a person fills `evaluations.json`, and the checker refuses any file that claims a real model output.

## What this project taught

- Writing the evaluation criteria first changes the prompt: `P3` stopped asking for "feedback" and started asking for at most three problems with a line number and a hint that stops short of the answer.
- Naming the risk is the useful half. "It might be wrong" is not a risk; "it hands over the finished solution and removes the exercise" is.
- An honest `0 of 6` is worth more than a made-up pass rate.

## Tests

```bash
python3 -m unittest discover -s tests    # 13 tests
```

## Requirements

Python 3.10 or newer. Standard library only.

## Interview question

**The scoring sheet is empty on purpose. Why not fill it with plausible scores?**

Because a score is a measurement, and filling it without a model answering and a person judging would be inventing data. An empty sheet with a stated criterion is an honest "not evaluated yet"; a filled sheet with invented numbers is a claim that would be quoted later as if it meant something. The tooling says plainly when nothing has been evaluated, which is the only way the file can be trusted when it is not empty.
