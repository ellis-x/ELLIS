[English](how-it-works.md) | 简体中文

# ELLIS 的工作流程

[← README](../README.zh-CN.md) · [参考](reference.zh-CN.md) · [并行轮次](parallel-rounds.md)（英文） · [编写适配器](writing-an-adapter.zh-CN.md)

每个任务维护一条谱系。先给未修改的 baseline 打分，作为根节点 `s000`；之后重复下面的循环，直到会话数达到 `max_sessions`，或者最近 `window_k` 次会话没能把最好成绩再提升超过 `min_improvement`。

```mermaid
flowchart LR
    S["选择起点"] --> P["生成提示词"] --> A["agent 会话"] --> E["评估"] --> R["归档"]
    R -. "直到达到上限，或会话不再带来提升" .-> S
```

- **会话从哪里开始。** `best` 取排名值最好的有效节点；`explore` 在所有有效节点中抽取，成绩越好越容易被抽中，已经被很多会话用作起点的节点则更少被抽中，因此较弱的节点仍有机会成为通向更好结果的垫脚石；
  `baseline` 总是从未修改的 baseline 出发，档案只作为参考。
- **和什么比较。** 每个结果都对照一个参考节点来读：baseline 有效时就是它，否则是第一个有效的会话。任务可以从零开始，这时第一个能用的版本就是衡量后续版本的标尺。
- **执行顺序。** 同一个任务内的会话按顺序进行，因为后一次要读前面的档案。不同任务之间并行，同时在跑的作业数不超过 `max_parallel`。
- **中断。** 运行可以随时停止；再次运行时会接回仍在运行的作业。已准备好但从未提交的会话（进程崩溃，或适配器拒绝了提交）保留原来的编号，但会按当前的任务说明、提示词和档案重新准备。

### 并行轮次

在某次运行的 `config.yaml` 里设置 `campaign.agents_per_round`，每一轮就会生成多个候选（默认 **1**）。
`campaign.max_parallel` 仍是全局的作业数上限。`strategy.selection` 可选 `greedy`、`probabilistic` 或
`genetic`。下一轮要等本轮所有候选和必要的复测都完成后才开始。genetic 模式维护一个种群，让每个 agent
把选中的父代成果组合起来，并可以再做变异，评估仍用任务原来的评估器。

详见[配置、选择语义和重启行为](parallel-rounds.md)（英文）。已有的配置保持原来的顺序执行方式。
