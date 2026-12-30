# Contributing

Corrections, clearer explanations and new exercises are all welcome.

## Propose a change

1. For a typo or a small fix, open a pull request directly. For anything larger, open an issue first, so
   nobody writes a lesson that does not fit.
2. Fork the repository, open it in its dev container and make the change on a branch.
3. Run the checks under [Check your change](#check-your-change).
4. Open a pull request that says what changes and why.

Found something wrong but have no time to fix it? An issue with the lesson, the command and what you saw
is just as useful. Report security problems privately, as described in [SECURITY.md](SECURITY.md).

Everyone follows the [code of conduct](CODE_OF_CONDUCT.md). By contributing, you agree that your work is
published under the [MIT license](LICENSE).

## What this course is about

An AI assistant writes the first draft. The reader has to judge it, prove what is wrong, and fix it. Every
lesson serves that: it teaches the language **through reading and repairing**, not through memorising syntax.

## Lesson layout

```
lessons/NN-short-name/
  README.md     the chapter: teaches the topic on its own
  draft.py       what an AI assistant answers to a realistic prompt: plausible, runs, and flawed
  fixed.py       the same job done well
  broken.py     the exercise
  verify.sh     checks the claims the chapter makes
  images/       diagrams
```

Other small programs may sit next to these. Every file is run by the chapter. The reference is
[lesson 05](lessons/05-functions/README.md). Read it before writing.

## Two readers, one chapter

Every chapter must work for someone who can barely read the language **and** for an experienced engineer who
wants depth. Someone reading only the README, without running anything, should understand the topic.

1. **Header:** navigation, time, prerequisites, what you can do afterwards.
2. **In plain words:** 120 to 200 words, one original everyday analogy, no code, no jargon. No other lesson
   uses the same analogy.
3. **Words you will meet:** the chapter's new terms, one sentence each.
4. **The problem:** a concrete situation that shows why the topic exists. No invented drama.
5. **The first draft:** the prompt, the code, its output, and an invitation to find the faults before a
   collapsed answer names them.
6. **How it works:** from first principles, in prose, with small programs and their real output.
7. **Let the tools find it:** which compiler warning, analyzer or linter rule catches it, and what none can.
8. **Design guidance,** then **reviewing AI-written code** for this topic: questions to ask in order, and one
   follow-up prompt that names a property to prove, not a fix.
9. **Common mistakes:** symptom, likely cause, fix. Prefer mistakes you reproduced.
10. **Break it, then fix it:** an exercise with a collapsed hint and a collapsed solution.
11. **The story so far,** **Trade-offs,** **Check yourself** (4 to 6 questions with collapsed answers),
    **Key points,** **Read more**.

Expect 2,500 to 4,000 words. Cut anything that does not help the reader.

## Rules

- Output in a chapter is real. Trim it, never invent it. Compare performance as ratios, because machines differ.
- The flaws in a first draft must be ones assistants and people really make. Do not write strawmen.
- Plain language. Define a term at first use. British spelling. No em-dashes. Original text only.
- Python 3.15. Run programs with `uv run python file.py`. Packages are listed in `pyproject.toml`.
- Say when a feature is newer than the previous release, and whether it is a preview.
- Commands run from the top folder of the repository.
- Use the course scenario: a yearly bird count by volunteers. All data is fictional.
- Pin the version of every package. Use few packages, and only well-known ones.
- Leave no files behind: experiments go to a temporary folder.
- Call scripts with `bash`, so they work without the executable bit.

## Diagrams

Pictures are PNG files with descriptive alt text. If your change needs a new one, describe it in your pull
request and a maintainer will draw it in the course's style.

## Check your change

```bash
bash lessons/NN-short-name/verify.sh
python3 scripts/replay.py lessons/NN-short-name/README.md | bash
python3 scripts/check_repo.py
```

Do not skip the second command. It runs the chapter's own commands in the reader's order. A passing
`verify.sh` has its own steps, so it does not notice a missing command or output that does not match.
Compare what you see with the chapter.