# Modern Python

**An AI assistant writes the first draft. You decide whether it is right.**

A hands-on course for working developers who no longer type every line themselves. You learn to read modern
Python with confidence, to find what is wrong in code that looks fine, to prove it, and to fix it. 26 lessons
and a capstone on **Python 3.15**, in a ready-made dev container.

![Course map in six stages: set up and read Python, modern Python, real applications, prove it, work with AI, and a capstone in which you repair a tool that an AI wrote.](images/course-map.png)

## Is this for you?

- You write Python with an assistant, and could not recite the syntax. That is fine here.
- You write scripts that work, and want them to survive other people, other data and next year.
- You know another language, and your Python looks like it.

It is not a first programming course. You should know what a variable, a loop and a function are.

## How each lesson works

- **Plain words first.** Every chapter opens with an everyday picture and the new terms.
- **The first draft.** A realistic prompt and the code an assistant gives back. It runs, and it has faults. Find
  them before you unfold the answer.
- **The mechanism.** Why it goes wrong, shown with small programs and their real output.
- **The tools.** Which linter rule or type check finds it, how to switch that on, and what no tool finds.
- **How to review it.** Questions to ask of any AI-written code on that topic.
- **Break it, then fix it,** and questions with answers you can unfold.

Terms are collected in the [glossary](GLOSSARY.md).

## Choose your path

| If you | Read | About |
|---|---|---|
| Want the whole course | All lessons in order, then the capstone | 40 hours |
| Cannot read Python comfortably yet | 01 to 08 | 10 hours |
| Mostly review what an assistant writes | 03 to 10, 12, 13, 15, 21 and 26 | 17 hours |
| Know Python and want it modern and solid | 02, 07 to 14, 17, 21 to 26. Open another lesson when one assumes something new to you | 22 hours |

## Start

**GitHub Codespaces** (nothing to install): choose **Code > Codespaces > Create codespace**. A machine with 2
cores is enough.

**Local**: open the folder in VS Code with Docker and the Dev Containers extension, then choose
**Reopen in Container**.

Run every command from the top folder of the repository. To see that all is well:

```bash
uv run python lessons/05-functions/fixed.py
```

Then open [lesson 01](lessons/01-which-python/README.md).

**Without the container** the lessons need [uv](https://docs.astral.sh/uv/), which also installs Python 3.15 for
you: run `uv sync` once. The programs run on Windows and macOS too; the check scripts need Bash.

## Lessons

### Part 1. Set up and read Python

| # | Lesson | You learn |
|---|---|---|
| 01 | [Which Python am I running?](lessons/01-which-python/README.md) | CPython and the others, where they come from and how they clash |
| 02 | [How Python runs](lessons/02-how-python-runs/README.md) | Bytecode, imports, start-up |
| 03 | [Names, values and operators](lessons/03-names-values-operators/README.md) | Every common operator, and what a name really is |
| 04 | [Control flow and comprehensions](lessons/04-control-flow-comprehensions/README.md) | Loops the Pythonic way |
| 05 | [Functions](lessons/05-functions/README.md) | What happens when you define, and when you call |
| 06 | [Collections and text](lessons/06-collections-text/README.md) | Choosing a collection, handling text |

### Part 2. Modern Python

| # | Lesson | You learn |
|---|---|---|
| 07 | [Projects with uv](lessons/07-projects-uv/README.md) | From a loose script to a project others can run |
| 08 | [Let the tools enforce the style](lessons/08-tools-enforce-style/README.md) | Rules that remember good Python for you |
| 09 | [Type hints](lessons/09-type-hints/README.md) | What a checker promises, and what it cannot |
| 10 | [Classes, dataclasses and protocols](lessons/10-classes-dataclasses-protocols/README.md) | Structure without ceremony |
| 11 | [Modelling and matching](lessons/11-modelling-matching/README.md) | Making wrong states impossible to write |
| 12 | [Iterators and generators](lessons/12-iterators-generators/README.md) | Data that flows, once |
| 13 | [Errors and cleaning up](lessons/13-errors-cleanup/README.md) | Failing well, releasing resources |
| 14 | [Decorators](lessons/14-decorators/README.md) | Functions that change functions |

### Part 3. Real applications

| # | Lesson | You learn |
|---|---|---|
| 15 | [Files, dates and messy data](lessons/15-files-dates-data/README.md) | CSV, encodings, time zones |
| 16 | [HTTP and validation](lessons/16-http-validation/README.md) | Talking to other systems, trusting nothing |
| 17 | [Async](lessons/17-async/README.md) | Waiting for many things at once |
| 18 | [Threads and processes](lessons/18-threads-processes/README.md) | The GIL, and life without it |
| 19 | [SQLite](lessons/19-sqlite/README.md) | A real database in the standard library |
| 20 | [Web API and command line](lessons/20-web-api-cli/README.md) | One core, two doors |

### Part 4. Prove it

| # | Lesson | You learn |
|---|---|---|
| 21 | [Testing](lessons/21-testing/README.md) | Tests that can fail |
| 22 | [Debugging and logging](lessons/22-debugging-logging/README.md) | Finding out what happened |
| 23 | [Performance](lessons/23-performance/README.md) | Measuring before changing |
| 24 | [Security](lessons/24-security/README.md) | The holes drafts leave open |
| 25 | [Packaging and shipping](lessons/25-packaging-shipping/README.md) | Handing your work to others |

### Part 5. Work with AI

| # | Lesson | You learn |
|---|---|---|
| 26 | [Reviewing AI-written code](lessons/26-reviewing-ai-code/README.md) | An order for reviewing, and what to ask for |

**[Capstone](capstone/README.md):** an AI wrote the bird count tool. It runs on the sample data, and it is not fit
for the count. Repair it, and let a script judge how it behaves.

Every lesson uses one scenario: a fictional yearly bird count by volunteers.

## Layout

```
lessons/NN-name/   README.md, draft.py, fixed.py, broken.py, verify.sh
capstone/          starter, reference solution, grader
scripts/           run all checks, check the repository, build the glossary
pyproject.toml     the packages the lessons use, pinned in uv.lock
```

Files named `draft` and `broken` are flawed on purpose.

## Troubleshooting

- **`uv` is not found:** run `bash .devcontainer/setup.sh`, then open a new terminal.
- **`python` starts another version than you expect:** [lesson 01](lessons/01-which-python/README.md) is about
  exactly that. `uv run python` always uses the course's.
- **Your numbers differ from the chapter:** they should. Compare the ratios.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). This is a community learning project, not official documentation of the
Python project. The first drafts were written by an AI model for this course, with prompts like those shown.

## License

[MIT](LICENSE). The software that the lessons install has its own licenses.