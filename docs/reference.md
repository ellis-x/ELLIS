English | [简体中文](reference.zh-CN.md)

# Reference

[← README](../README.md) · [How it works](how-it-works.md) · [Parallel rounds](parallel-rounds.md) · [Writing an adapter](writing-an-adapter.md)

Everything the README leaves out: every command, where each setting lives, what a task declares, and
what a run leaves on disk.

- [Commands](#commands)
- [The evaluator and the agent](#the-evaluator-and-the-agent)
- [Where to change what](#where-to-change-what)
- [What you declare](#what-you-declare)
- [What you get](#what-you-get)
- [What is in the archive](#what-is-in-the-archive)
- [The watch page](#the-watch-page)
- [Tests](#tests)

## Commands

`<target>` is a task directory or a campaign directory. For a task directory, `--name` picks one of its
runs (`default` when left out).

```sh
ellis init mytask                    # a new task directory to fill in
ellis check <target> [--prompt]      # what a run would do, and its first prompt; starts nothing
ellis run <target> [--name N]        # can be interrupted and run again
ellis watch <target> [--open]        # the lineage and best value in the browser, live
        [--agent claude/<model> | --agent-command "..."] [--sessions N] [--start best|explore|baseline] [--watch]
                                            # ... the settings of a task directory's run, given at its first run
ellis status <target>
ellis report <target> [--task T]
ellis export <target>
ellis reset <target> --task T                               # start one task over
ellis flag  <target> --task T --session S --flag NAME --reason "..." [--level hard|soft|void]
ellis clear <target> --task T --session S --reason "..."
ellis new campaigns/first            # a commented campaign config.yaml to edit
```

A campaign is a directory whose `config.yaml` is its only configuration, and everything it produces
stays in that directory. A task directory's runs are campaigns too: `ellis run mytask` writes
`mytask/runs/default/config.yaml` the first time, and that file is the run's configuration from then on.

`ellis new` writes a config that lists every setting with a comment; `ellis check` reads a
config (or a task directory) and says what it amounts to before anything is spent.

`run` stays in the foreground for as long as the campaign lasts and prints a line per archived session.
For a long campaign, start it where it survives your terminal (`nohup`, `tmux`) and send its output to a
file. If it is stopped, jobs already submitted keep going, and the next `run` picks them up.

`prompt.carry` sets what a session inherits from the ones before it, independently of what it starts
from: `full` (the table, every report, every session's work), `reports` (without the work) or `none`
(no archive, and the prompt does not mention one).

**Several runs** of one task sit side by side: `--name` starts another, with another agent or other
settings. Without it the run is `default`.

## The evaluator and the agent

**The evaluator** can be any program. It is run in a clean copy of one version of the work and prints,
as its last line, `{"checks": {...}, "metrics": {...}}`. A version counts only when every check is
true, and the metric named in `task.yaml` must be among the metrics.

**The agent** is one of:

| `--agent` | Runs |
|---|---|
| `claude/<model>[:<effort>]` | Claude Code, without interaction |
| `codex/<model>[:<effort>]` | Codex, without interaction |
| `--agent-command "<shell command>"` instead | anything else: the command gets the prompt on its standard input and in the file `$EVOLVE_PROMPT`, and runs in the working copy |

The two named agents are started with their permission prompts turned off (Claude Code with
`--dangerously-skip-permissions`, Codex with `--dangerously-bypass-approvals-and-sandbox`). The agent can
edit any file and run any command that your account can, not only inside the task's working copy. Run
ELLIS on a machine, container or VM where that is acceptable.

## Where to change what

| To | Do |
|---|---|
| record several metrics, gate on some checks only, score a new best again | write a `declaration` in `task.yaml` instead of `metric` ([What you declare](#what-you-declare)) |
| reword the task-specific sentences of the prompt | add `prompt:` to `task.yaml` |
| change the stop rule, what sessions inherit, or add rules for every session | edit `mytask/runs/<name>/config.yaml` |
| generate several candidates per round, or evolve a population | set `campaign.agents_per_round` and `strategy.selection` ([Parallel rounds](parallel-rounds.md)) |
| run several tasks side by side | write a campaign config: `ellis new campaigns/first` |
| run sessions on other machines, archive work that is not a set of file changes, read usage in your own way, check what an agent did | [write an adapter](writing-an-adapter.md) |

## What you declare

An adapter gives a declaration for each task, and a campaign may override parts of it:

```yaml
metrics:                          # every number the evaluator reports
  pass_rate: {direction: max, scale: absolute, anchor: baseline, format: "{:.1%}"}
  tokens:    {direction: min, scale: absolute}
gate: [builds, tests_unchanged]   # the checks a version must pass to be valid (default: all it reports)
rank_by: pass_rate                # the one metric that picks starting points and feeds the stop rule
show: [pass_rate, tokens]         # what later sessions see
confirm: {samples: 2, aggregate: median}   # score a new best again before trusting it (optional)
flags: {suspicious_access: hard}  # levels of the flags the adapter raises
artifact: patch                   # the form a session's work is archived in
```

- **direction** says which way is better; **scale** says whether differences (`absolute`) or quotients
  (`ratio`) are what compare, which decides how selection weighs candidates and how `min_improvement`
  is read (an amount, or a percentage); **anchor** says where the best-so-far curve starts: the
  baseline's value by default, and the first valid session's when the baseline has none. **marks**
  (optional, e.g. `marks: {"known best": 0.92}`) are values drawn as lines on the watch page's curve;
  they never rank and may change during a lineage.
- The evaluator reports named **checks** for each version it scores. A version is valid when every check
  in `gate` is true; a check that was not reported counts as failed.
- Ranking uses a single metric. Others are recorded, shown and exported.
- The declaration in force when the baseline is archived is fixed for that lineage. To change it,
  reset the task. Two parts are exceptions. `confirm` follows `config.yaml` on the next `run` (recorded as a
  `confirm_changed` event), so repeat scorings can be turned down or off mid-campaign for their cost; a
  confirmation already requested still finishes with the scorings it was asked for. A metric's marks are
  only drawn, never ranked, so the lineage takes the configured ones.

## What you get

Everything a run produces is in its own directory: `<task>/runs/<name>/` for a task directory, the
campaign directory otherwise. Relative to it:

| You want | Look at |
|---|---|
| how each task ended up | `summary.md` (also printed by `ellis report`) |
| one task session by session: every metric, the best so far, flags | `tasks/<task>/archive/matrix.md` (`ellis report --task <task>`) |
| the best work itself | `tasks/<task>/archive/artifacts/<best session>.patch`: a diff against the task's baseline, to apply with `git apply` in a copy of `workspace/` |
| what a session was told | `tasks/<task>/sessions/<sid>/input/prompt.md` and `archive.md` |
| what a session said it did and learned | `tasks/<task>/sessions/<sid>/derived/report.md` |
| what the agent actually did | `tasks/<task>/sessions/<sid>/raw/`, whatever the adapter keeps (the built-in one keeps the agent's output and the evaluator's result) |
| why a starting point was chosen | `tasks/<task>/sessions/<sid>/input/selection.json` |
| everything that happened, in order | `events.jsonl` |
| tables and lineage graphs for analysis | `exports/` after `ellis export`: `nodes.csv`, `scores.csv`, `best_so_far.csv`, `<task>/lineage.{json,dot,mmd}` |

Nothing is overwritten: every session keeps its inputs, its raw outputs and what was derived from them,
with a checksum of every file, so a result can be traced back and a different analysis can be run later.

## What is in the archive

```
<campaign>/
  config.yaml  provenance.json  state.json  summary.{json,md}
  events.jsonl                       every state change, with a timestamp and the task
  tasks/<task>/
    task.json                        the declaration this lineage is fixed to
    sessions/<sid>/
      input/     prompt.md archive.md start.* selection.json spec.json
      raw/       whatever the adapter keeps (transcripts, logs, evaluator output)
      derived/   scores.json report.md stats.json artifacts/
      job.json node.json manifest.json (sha256 of every file)
    archive/     nodes/ artifacts/ archive.jsonl matrix.{json,md}    the view the next agent reads
  exports/       <task>/lineage.{json,dot,mmd}  nodes.csv scores.csv best_so_far.csv
```

Every node has the same skeleton, whatever the task: its place in the lineage, its archived work
(`kind`, `fingerprint`, `summary`), every scored version with its checks and metrics, whether it is
valid, the value it is ranked by, the agent's report, timing, usage, and its flags.

**Flags** say that a node's result should not be taken at face value. Each has a level: `soft` is
recorded and shown; `hard` keeps the node from being a starting point, a best, or part of the stop
curve; `void` says no session happened. The adapter raises flags and declares their levels; a person can
add one with `ellis flag` and lift them with `ellis clear`. The framework raises two of its
own: `duplicate` (soft) when a session's work is identical to an earlier node's, for artifact kinds that
can tell, and `confirmation_failed` (hard) when a repeat scoring rejects work the first scoring accepted.

**Artifact kinds** describe the form of a session's work. The adapter produces the bytes and restores
them as a later session's starting point; the kind summarises them for the prompt, renders them for the
full archive, and gives a fingerprint when equal bytes mean equal work. `patch` (a diff against the
baseline) and `text` (one document) are included; `ellis.artifacts.register_artifact` adds
another.

## The watch page

`ellis run <target> --watch` and `ellis watch <target>` serve the watch page, the
[EvolveVista](https://github.com/ellis-x/EvolveVista) plugin (`ellis install-watch` installs or updates
it). Either prints an address on this machine, `http://127.0.0.1:8765/#live=...`; `--open` opens it.

| On the page | What it shows |
|---|---|
| **Lineage** | every session as a circle connected to the one it started from, with the value it is ranked by and its change against that parent. Running sessions appear as soon as they are submitted. |
| **Best-so-far curve** | the best value after each session, against the reference |
| **Session details** | click a circle for its measurements, flags, cost and the report the agent wrote |
| **Tasks** | a campaign with several tasks shows them as tabs |
| **Analysis** | drag a session onto the analysis area for its [TraceVista analysis](../README.md#-understand-every-session) |

`--port` picks another port; a taken one falls back to a free port. `--analyst` and `--no-agents` are
passed to EvolveVista, whose [README](https://github.com/ellis-x/EvolveVista#analyse-a-session) describes
them.

ELLIS's side is the snapshot, `ellis/snapshot.py`: the campaign as one JSON object, read from the archive
only, which the page receives each time the campaign changes.

## Tests

```sh
uv pip install -p .venv pytest && .venv/bin/python -m pytest -q
```

`tests/fake_adapter.py` stands in for an adapter without running anything; two tests run task
directories end to end with the built-in adapter and need `git`.
