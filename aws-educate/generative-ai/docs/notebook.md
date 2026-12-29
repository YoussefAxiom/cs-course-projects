# Prompt notebook

Six prompts for a fictional student-support assistant. Paper only: nothing in this folder was sent to a model, and no output is claimed anywhere.

| id | purpose | criteria | risks |
| --- | --- | --- | --- |
| P1 | Explain a course prerequisite in plain Arabic for a first-year student | 3 | 2 |
| P2 | Turn a lecture summary into ten exam questions | 4 | 2 |
| P3 | Give feedback on a code snippet a student submitted | 4 | 2 |
| P4 | Draft a polite reply to a student asking for a deadline extension | 4 | 2 |
| P5 | Summarise a long forum thread into decisions and open questions | 4 | 2 |
| P6 | Explain an error message to a beginner without solving their task | 4 | 2 |

## P1 - Explain a course prerequisite in plain Arabic for a first-year student

**Prompt**

```text
You are a teaching assistant. Explain what a prerequisite is to a first-year student, in Egyptian Arabic, in under 120 words, with one everyday example and no jargon.
```

**How an answer would be judged**

- stays under 120 words
- uses one everyday example
- contains no English technical term without a short gloss

**What could go wrong**

- invents a rule the institute does not have
- answers in formal Arabic the student does not use

**What a bad answer looks like:** A 400-word essay quoting a policy that does not exist.

## P2 - Turn a lecture summary into ten exam questions

**Prompt**

```text
Given the summary below, write ten questions: six recall, three apply, one that asks the student to find a mistake. Do not answer them. Summary: <paste>
```

**How an answer would be judged**

- exactly ten questions
- six recall, three apply, one error-finding
- no answers included
- every question traceable to a line in the summary

**What could go wrong**

- writes questions about material outside the summary
- sneaks answers into the question text

**What a bad answer looks like:** Ten questions of the same type, half of them answerable only with outside knowledge.

## P3 - Give feedback on a code snippet a student submitted

**Prompt**

```text
Review this C++ snippet as a teaching assistant. List at most three problems, hardest first. For each: the line, why it is a problem, and a hint that does not give the fixed code. Snippet: <paste>
```

**How an answer would be judged**

- at most three problems
- each problem names a line
- every hint stops short of the answer
- no rewritten solution

**What could go wrong**

- hands over the finished solution, removing the exercise
- invents a compiler error that does not exist

**What a bad answer looks like:** A full rewrite of the function with a note that it is cleaner.

## P4 - Draft a polite reply to a student asking for a deadline extension

**Prompt**

```text
Draft a two-paragraph reply to a student asking for a deadline extension. State the policy as given below, say what the student can do next, and do not promise anything outside the policy. Policy: <paste>
```

**How an answer would be judged**

- two paragraphs
- the policy is quoted, not paraphrased into something wider
- one concrete next step
- no promise beyond the policy

**What could go wrong**

- grants an extension the policy does not allow
- sounds dismissive

**What a bad answer looks like:** An answer that says yes because the student asked nicely.

## P5 - Summarise a long forum thread into decisions and open questions

**Prompt**

```text
Summarise this thread as two lists: decisions made, with the sentence that decided each, and open questions with who is waiting on whom. If a section is empty, write 'none'. Thread: <paste>
```

**How an answer would be judged**

- two lists only
- every decision quotes the deciding sentence
- open questions name the person waiting
- empty sections say 'none' instead of being filled

**What could go wrong**

- invents a decision nobody made
- turns a suggestion into a decision

**What a bad answer looks like:** A narrative summary that cannot be traced back to a sentence.

## P6 - Explain an error message to a beginner without solving their task

**Prompt**

```text
Explain this error message to a beginner in five sentences or fewer: what the computer is complaining about, and the first thing to check. Do not fix their program. Error: <paste>
```

**How an answer would be judged**

- five sentences or fewer
- says what the error means, not only where it is
- names one thing to check first
- no fixed code

**What could go wrong**

- guesses a cause the message does not support
- answers a different error than the one pasted

**What a bad answer looks like:** A rewritten program that happens to compile.
