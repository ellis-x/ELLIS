<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/logo.dark.svg">
  <img src="docs/images/logo.svg" alt="ELLIS" width="250">
</picture>

**Expect more from your agents.**

**E**volving **L**earning **L**oop for **I**ntelligent **S**ystems.<br/>
An outer loop that chains coding-agent sessions into a lineage,<br/>
so isolated runs turn into compounding progress.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](pyproject.toml)
[![Agents: Claude Code · Codex · any CLI](https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20any%20CLI-5a48d6.svg)](#-use-it-on-your-own-task)
[![Website](https://img.shields.io/badge/website-ellis--x.github.io-black.svg)](https://ellis-x.github.io)

[**Quick start**](#-quick-start) · [**Your own task**](#-use-it-on-your-own-task) · [**Live the evolution**](#-live-the-evolution) · [**Understand a session**](#-understand-every-session) · [Docs](#-documentation) · [Blog](https://ellis-x.github.io/blog.html)

**English** · [简体中文](README.zh-CN.md)

</div>

<table>
  <tr>
    <td width="33%" align="center" valign="top">
      <a href="#-quick-start"><img src="docs/images/card-ellis.svg" alt="The ELLIS loop, animated: pick a start, run a fresh agent session, evaluate it, archive it, and repeat" width="100%"></a>
      <br/>
      <b>Evolve</b> · <a href="#-quick-start">ELLIS</a>
      <br/>
      <sub>Every session builds on earlier work, so progress compounds.</sub>
    </td>
    <td width="33%" align="center" valign="top">
      <a href="#-live-the-evolution"><img src="docs/images/card-evolvevista.svg" alt="EvolveVista, animated: a lineage of sessions grows node by node while the best-so-far curve climbs beside it" width="100%"></a>
      <br/>
      <b>Oversee</b> · <a href="https://github.com/ellis-x/EvolveVista">EvolveVista</a>
      <br/>
      <sub>The whole search at a glance, live: which branch paid off, and where the curve flattened.</sub>
    </td>
    <td width="33%" align="center" valign="top">
      <a href="#-understand-every-session"><img src="docs/images/card-tracevista.svg" alt="TraceVista, animated: zooming from system states into work phases, then actions, then the raw record behind an action" width="100%"></a>
      <br/>
      <b>Understand</b> · <a href="https://github.com/ellis-x/TraceVista">TraceVista</a>
      <br/>
      <sub>What one session actually did, down to the original records.</sub>
    </td>
  </tr>
</table>

## 💡 Why ELLIS

One agent session ends, and what it learned ends with it. ELLIS keeps a **lineage** for each task: every
session starts from an earlier session's work, is told what the earlier ones tried, and is archived with
everything it produced. The loop decides where the next session starts and when the task has stopped
improving.

- 🧬 **A lineage, not a pile of runs.** Later sessions start from archived work and read the reports of those before them.
- 🎯 **Your task, your rules.** The framework owns the loop and the archive. What is measured, which way is better and what makes a result valid come from you.
- 🤖 **Any agent.** Claude Code, Codex, or any shell command that reads a prompt.
- 📦 **Nothing is lost.** Every session is archived with its inputs, raw outputs and scores, and an interrupted run picks up where it stopped.
- 🔀 **One at a time, or a population.** Several candidates per round, with greedy, probabilistic or genetic selection.

## ⚡ Quick start

Needs Python 3.10 or newer, and `git`.

```sh
git clone https://github.com/ellis-x/ELLIS.git && cd ELLIS
uv venv -p 3.11 .venv && uv pip install -p .venv -e .

.venv/bin/ellis run examples/golf
```

<p align="center">
  <img src="docs/images/quickstart.svg" alt="A terminal running .venv/bin/ellis run examples/golf and printing its output: the baseline is scored at 466 bytes, each session starts from the best one so far and is archived with its value, down to 163 bytes; the run stops when three sessions bring no gain and prints the summary table" width="820">
</p>

[`examples/golf`](examples/golf) asks for a correct program that is as short as possible. A scripted
stand-in plays the agent, so it runs in a few seconds without any account, and prints what you see above.

## 🚀 Use it on your own task

Four commands, from nothing to a result.

### 📝 1 · Set up a task

```sh
ellis init mytask
```

Creates the task directory. Three things are yours to fill in:

```
mytask/
├── workspace/      the starting files
├── task.yaml       what to do, how to score a version, which number ranks
└── evaluate.py     scores one version: prints one JSON line
```

The evaluator can be any program. It is run in a clean copy of one version of the work and prints, as its
last line, `{"checks": {...}, "metrics": {...}}`. A version counts only when every check is true.

### 🔍 2 · Preview

```sh
ellis check mytask --agent claude/<model> --prompt
```

Starts no job and calls no agent. It says how sessions will be ranked, what counts as valid, when the run
stops, and shows the first prompt the agent will get.

### ▶️ 3 · Run

```sh
ellis run mytask --agent claude/<model> --sessions 6
```

Scores the starting files, then runs session after session, each starting from an archived version.
Interrupt it whenever you like; the same command picks up where it stopped.

`--start` says which version a session starts from. Which one works better depends on the task, and on
the model and agent:

| `--start` | Starts from | Suits |
|---|---|---|
| `best` (default) | the best valid version so far | tasks where most attempts move the score |
| `explore` | any valid version, better ones more often | tasks where gains are rare and need exploring |
| `baseline` | the starting files, every time | starting fresh each time, with the archive as context only |

`--agent` takes `claude/<model>[:<effort>]` (Claude Code) or `codex/<model>[:<effort>]` (Codex). For any
other agent, give `--agent-command "<shell command>"` instead: the command gets the prompt on its standard
input and runs in the working copy.

Claude Code and Codex are started with their permission prompts turned off, so run ELLIS where you are
comfortable letting an agent edit files and run commands unattended
([details](docs/reference.md#the-evaluator-and-the-agent)).

### 🏆 4 · Get the best version

```sh
ellis report mytask --task mytask
```

Prints every session's score, its change against the reference, and the best so far. Everything is kept
under `mytask/runs/default/`:

| You want | Look at |
|---|---|
| the best work itself | `tasks/mytask/archive/artifacts/<best session>.patch`, a diff to `git apply` |
| every session's metrics and flags | `tasks/mytask/archive/matrix.md` |
| what a session was told, and what it said it did | `tasks/mytask/sessions/<sid>/input/prompt.md`, `derived/report.md` |
| what the agent actually did | `tasks/mytask/sessions/<sid>/raw/` |

[The full list](docs/reference.md#what-you-get) is in the reference.

<details>
<summary><b>The four steps in one picture</b>, with what each file contains and what each command prints</summary>
<br/>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/workflow.dark.png">
  <img src="docs/images/workflow.png" alt="The four steps of using ELLIS: set up a task with init, preview with check, run, and read the results" width="820">
</picture>

</details>

## 📈 Live the evolution

The watch page is a plugin, [**EvolveVista**](https://github.com/ellis-x/EvolveVista). Install it once,
then watch a run while it is going or after it ended:

```sh
ellis install-watch                                         # once; run it again to update
ellis run mytask --agent claude/<model> --watch --open      # run and watch
ellis watch mytask --open                                   # or from another terminal, or after it ended
```

<p align="center">
  <a href="https://github.com/ellis-x/EvolveVista"><img src="docs/images/evolvevista.png" alt="The watch page: a task's lineage and best-so-far curve with one session's details on the left, and that session's TraceVista analysis on the right" width="100%"></a>
</p>
<p align="center"><sub>One task on the watch page: the lineage of its sessions, the best-so-far curve and the details of s004 on the left; s004's TraceVista analysis on the right.</sub></p>

Every session is a circle connected to the one it started from, and appears as soon as it is submitted.
Click one for its measurements, flags, cost and report. [More about the page](docs/reference.md#the-watch-page).

## 🧭 Understand every session

A score says how far a session got. It does not say what the agent tried, why it changed direction, or
what the final version rests on. Drag any finished session onto the analysis area of the watch page and it
opens in [**TraceVista**](https://github.com/ellis-x/TraceVista): start with the big picture, unfold the
details, and check the original evidence.

https://github.com/user-attachments/assets/2a7f474b-ba02-4f01-85b6-4652edecaf76

<table>
  <tr>
    <td width="50%" align="center" valign="top">
      <a href="https://github.com/ellis-x/TraceVista#unfold-the-details"><img src="https://raw.githubusercontent.com/ellis-x/TraceVista/main/docs/images/semantic-zoom.gif" alt="TraceVista: the map switches from system states to work phases and actions while the story expands to the same place" width="100%"></a>
      <br/>
      <b>Unfold the details</b>
      <br/>
      <sub>System states → work phases → actions → raw records, on one canvas.</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <a href="https://github.com/ellis-x/TraceVista#inspect-the-originals"><img src="https://raw.githubusercontent.com/ellis-x/TraceVista/main/docs/images/raw-evidence.gif" alt="TraceVista: a state in the story expands to its work phases, an action, and the original records behind it" width="100%"></a>
      <br/>
      <b>Check the evidence</b>
      <br/>
      <sub>Every summary opens onto the agent's own messages, tool calls and results.</sub>
    </td>
  </tr>
</table>

The analysis is written by an agent on this machine or a model you pick, and is kept with the campaign.
TraceVista also works on its own, for any Claude Code, Codex or Pi session:
[try it in the browser](https://tracevista.pages.dev/).

## 📚 Documentation

| To | Read |
|---|---|
| see how a start is chosen, when a run stops, and how it resumes | [How it works](docs/how-it-works.md) |
| run several candidates per round, or evolve a population | [Parallel rounds](docs/parallel-rounds.md) |
| look up a command, a setting, the declaration, or a file in the archive | [Reference](docs/reference.md) |
| run sessions on other machines, or evaluate in your own way | [Writing an adapter](docs/writing-an-adapter.md) |
| rank a task by how fast something runs | [Tasks ranked by speed](docs/timing-tasks.md) |

## 📄 License

Released under the [MIT License](LICENSE).
