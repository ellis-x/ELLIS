English | [简体中文](how-it-works.zh-CN.md)

# How ELLIS works

[← README](../README.md) · [Reference](reference.md) · [Parallel rounds](parallel-rounds.md) · [Writing an adapter](writing-an-adapter.md)

Each task keeps one lineage. The unmodified baseline is scored first and becomes its root, `s000`; after
that the loop repeats until `max_sessions` sessions have run, or the last `window_k` of them did not beat
the best value by more than `min_improvement`.

```mermaid
flowchart LR
    S["Select a start"] --> P["Build the prompt"] --> A["Agent session"] --> E["Evaluate"] --> R["Archive"]
    R -. "until the limit, or sessions stop helping" .-> S
```

- **Where a session starts.** `best` takes the valid node with the best ranking value; `explore` draws
  among all valid nodes, more often the better ones and less often those many sessions already started
  from, so a weaker node can still become a stepping stone; `baseline` always starts from the unmodified
  baseline and uses the archive as context only.
- **What it is compared with.** Every result is read against a reference: the baseline when it is valid,
  and otherwise the first session that is. A task may start from nothing, and then the first working
  version is the yardstick for the later ones.
- **What runs when.** Sessions of one task run one after another, because each reads the archive of
  those before it. Different tasks run side by side, up to `max_parallel` jobs at once.
- **Interruptions.** A run can be stopped at any point; running it again re-attaches to jobs that are
  still going. A session that was prepared but never submitted (a crash, or a submit the adapter
  refused) keeps its id but is prepared again from the current instruction, prompt and archive.

### Parallel rounds

Set `campaign.agents_per_round` in a run's `config.yaml` to generate several candidates per round
(default **1**). `campaign.max_parallel` remains the global job limit. Choose `strategy.selection:
greedy`, `probabilistic`, or `genetic`. The next round waits for all candidates and required repeat
scoring. Genetic mode maintains a population and asks each agent to combine selected parent artifacts and
optionally mutate the result, using the task's original evaluator.

See [configuration, selection semantics and restart behavior](parallel-rounds.md). Existing
configurations retain their sequential behavior.
