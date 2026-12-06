<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/logo.dark.svg">
  <img src="docs/images/logo.svg" alt="ELLIS" width="250">
</picture>

**对你的 agent，期待更多。**

**E**volving **L**earning **L**oop for **I**ntelligent **S**ystems.<br/>
套在 coding agent 会话之外的一层循环：把一次次会话连成谱系，<br/>
让孤立的运行变成不断累积的进展。

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](pyproject.toml)
[![Agents: Claude Code · Codex · any CLI](https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20any%20CLI-5a48d6.svg)](#-用在自己的任务上)
[![Website](https://img.shields.io/badge/website-ellis--x.github.io-black.svg)](https://ellis-x.github.io)

[**快速开始**](#-快速开始) · [**用在自己的任务上**](#-用在自己的任务上) · [**进化直播**](#-进化过程直播) · [**读懂会话**](#-读懂每一次会话) · [文档](#-文档) · [博客](https://ellis-x.github.io/blog.html)

[English](README.md) · **简体中文**

</div>

<table>
  <tr>
    <td width="33%" align="center" valign="top">
      <a href="#-快速开始"><img src="docs/images/card-ellis.svg" alt="ELLIS 的循环（动画）：选择起点，运行一次全新的 agent 会话，评估，归档，再重复" width="100%"></a>
      <br/>
      <b>进化</b> · <a href="#-快速开始">ELLIS</a>
      <br/>
      <sub>每次会话都在之前的成果上继续，进展因此不断累积。</sub>
    </td>
    <td width="33%" align="center" valign="top">
      <a href="#-进化过程直播"><img src="docs/images/card-evolvevista.svg" alt="EvolveVista（动画）：会话谱系一个节点一个节点地生长，旁边的最好值曲线随之上升" width="100%"></a>
      <br/>
      <b>纵览</b> · <a href="https://github.com/ellis-x/EvolveVista">EvolveVista</a>
      <br/>
      <sub>整场搜索实时一目了然：哪条分支带来了提升，曲线在哪里走平。</sub>
    </td>
    <td width="33%" align="center" valign="top">
      <a href="#-读懂每一次会话"><img src="docs/images/card-tracevista.svg" alt="TraceVista（动画）：从系统状态放大到工作阶段，再到动作，最后打开动作背后的原始记录" width="100%"></a>
      <br/>
      <b>读懂</b> · <a href="https://github.com/ellis-x/TraceVista">TraceVista</a>
      <br/>
      <sub>一次会话到底做了什么，一直追到原始记录。</sub>
    </td>
  </tr>
</table>

## 💡 为什么用 ELLIS

一次 agent 会话结束，它学到的东西也就到此为止。ELLIS 为每个任务维护一条**谱系**：每次会话从某次早先会话的成果出发，能读到之前各次会话试过什么，结束后连同产生的全部内容一起归档。下一次会话从哪里开始、任务何时不再有进展，由这层循环决定。

- 🧬 **是谱系，不是一堆互不相干的运行。** 后面的会话从已归档的成果出发，并能读到前面各次会话的报告。
- 🎯 **你的任务，你定规则。** 框架只负责循环和档案；测量什么、哪个方向更好、怎样的结果算有效，都由你提供。
- 🤖 **任意 agent。** Claude Code、Codex，或任何能读取提示词的 shell 命令。
- 📦 **什么都不丢。** 每次会话连同输入、原始输出和得分一起归档；运行中断后可以从停下的地方接着跑。
- 🔀 **一次一个，或一个种群。** 每轮可以生成多个候选，选择策略有 greedy、probabilistic、genetic 三种。

## ⚡ 快速开始

需要 Python 3.10 或更高版本，以及 `git`。

```sh
git clone https://github.com/ellis-x/ELLIS.git && cd ELLIS
uv venv -p 3.11 .venv && uv pip install -p .venv -e .

.venv/bin/ellis run examples/golf
```

<p align="center">
  <img src="docs/images/quickstart.svg" alt="终端里运行 .venv/bin/ellis run examples/golf 并打印输出：baseline 得分 466 字节，每次会话从当前最好的会话出发并连同得分一起归档，一直降到 163 字节；连续三次会话没有提升后运行停止，并打印汇总表" width="820">
</p>

[`examples/golf`](examples/golf) 要求写出尽可能短的正确程序。agent 由一个脚本替身扮演，所以几秒钟就能跑完，不需要任何账号，打印的内容就是上面这些。

## 🚀 用在自己的任务上

四条命令，从零到出结果。

### 📝 1 · 准备任务

```sh
ellis init mytask
```

创建任务目录。有三样东西需要你来填：

```
mytask/
├── workspace/      起始文件
├── task.yaml       要做什么、怎样给一个版本打分、按哪个数值排名
└── evaluate.py     给一个版本打分：输出一行 JSON
```

打分程序可以是任何程序。它在成果某个版本的一份干净副本里运行，最后一行输出
`{"checks": {...}, "metrics": {...}}`。只有所有检查都为真，这个版本才算数。

### 🔍 2 · 预览

```sh
ellis check mytask --agent claude/<model> --prompt
```

不启动任何作业，也不调用 agent。它会说明会话如何排名、怎样算有效、运行何时停止，并给出 agent 将收到的第一条提示词。

### ▶️ 3 · 运行

```sh
ellis run mytask --agent claude/<model> --sessions 6
```

先给起始文件打分，然后一次接一次地运行会话，每次都从某个已归档的版本出发。随时可以中断；再执行同一条命令，就从停下的地方继续。

`--start` 决定会话从哪个版本出发。哪种更合适，取决于任务，也取决于模型和 agent：

| `--start` | 从哪里出发 | 适合 |
|---|---|---|
| `best`（默认） | 目前最好的有效版本 | 大多数尝试都能推动得分的任务 |
| `explore` | 任意有效版本，成绩越好越容易被选中 | 提升很少出现、需要不断探索的任务 |
| `baseline` | 每次都从起始文件 | 每次都重新开始、档案只作参考的做法 |

`--agent` 可以写 `claude/<model>[:<effort>]`（Claude Code）或 `codex/<model>[:<effort>]`（Codex）。其他 agent 改用 `--agent-command "<shell 命令>"`：命令从标准输入得到提示词，在工作副本里运行。

Claude Code 和 Codex 启动时都关闭了权限确认，会不经询问地修改文件、执行命令，请在你放心让 agent 这样做的环境里运行 ELLIS（[详情](docs/reference.zh-CN.md#打分程序和-agent)）。

### 🏆 4 · 拿到最好的版本

```sh
ellis report mytask --task mytask
```

打印每次会话的得分、相对参考节点的变化，以及当前最好成绩。所有内容都保存在 `mytask/runs/default/` 下：

| 想要 | 看哪里 |
|---|---|
| 最好的成果本身 | `tasks/mytask/archive/artifacts/<最好的会话>.patch`，一份可以用 `git apply` 应用的 diff |
| 每次会话的指标和标记 | `tasks/mytask/archive/matrix.md` |
| 某次会话收到的提示词，以及它自述做了什么 | `tasks/mytask/sessions/<sid>/input/prompt.md`、`derived/report.md` |
| agent 实际做了什么 | `tasks/mytask/sessions/<sid>/raw/` |

[完整清单](docs/reference.zh-CN.md#产出是什么)见参考文档。

<details>
<summary><b>一张图看完四步</b>：每个文件里有什么、每条命令打印什么</summary>
<br/>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/workflow.zh-CN.dark.png">
  <img src="docs/images/workflow.zh-CN.png" alt="使用 ELLIS 的四步：用 init 准备任务，用 check 预览，运行，读结果" width="820">
</picture>

</details>

## 📈 进化过程直播

查看页面是一个插件 [**EvolveVista**](https://github.com/ellis-x/EvolveVista)。装一次即可，之后运行过程中或跑完之后都能看：

```sh
ellis install-watch                                         # 装一次；再运行一次就是更新
ellis run mytask --agent claude/<model> --watch --open      # 边跑边看
ellis watch mytask --open                                   # 或者在另一个终端里看，跑完之后也能看
```

<p align="center">
  <a href="https://github.com/ellis-x/EvolveVista"><img src="docs/images/evolvevista.png" alt="查看页面：左边是一个任务的谱系、最好值曲线和一个会话的详情，右边是这个会话的 TraceVista 分析" width="100%"></a>
</p>
<p align="center"><sub>查看页面上的一个任务：左边是会话谱系、最好值曲线和 s004 的详情；右边是 s004 的 TraceVista 分析。</sub></p>

每个会话是一个圆圈，连到它起点所在的会话，一提交就会出现。点圆圈可以看它的各项指标、标记、花费和报告。
[页面的更多说明](docs/reference.zh-CN.md#查看页面)。

## 🧭 读懂每一次会话

得分只说明一次会话走了多远，说明不了 agent 试过什么、为什么改变方向、最终版本的依据是什么。把任何一次已结束的会话拖到查看页面的分析区，它就会在 [**TraceVista**](https://github.com/ellis-x/TraceVista) 里打开：先看全貌，再展开细节，最后核对原始证据。

https://github.com/user-attachments/assets/2a7f474b-ba02-4f01-85b6-4652edecaf76

<table>
  <tr>
    <td width="50%" align="center" valign="top">
      <a href="https://github.com/ellis-x/TraceVista#unfold-the-details"><img src="https://raw.githubusercontent.com/ellis-x/TraceVista/main/docs/images/semantic-zoom.gif" alt="TraceVista：地图从系统状态切换到工作阶段和动作，故事同步展开到同一位置" width="100%"></a>
      <br/>
      <b>展开细节</b>
      <br/>
      <sub>系统状态 → 工作阶段 → 动作 → 原始记录，都在同一张画布上。</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <a href="https://github.com/ellis-x/TraceVista#inspect-the-originals"><img src="https://raw.githubusercontent.com/ellis-x/TraceVista/main/docs/images/raw-evidence.gif" alt="TraceVista：故事里的一个状态展开为它的工作阶段、一个动作，以及动作背后的原始记录" width="100%"></a>
      <br/>
      <b>核对证据</b>
      <br/>
      <sub>每条摘要都能打开 agent 自己的消息、工具调用和结果。</sub>
    </td>
  </tr>
</table>

分析由本机的 agent 或你选的模型来写，并与 campaign 保存在一起。TraceVista 也可以单独使用，适用于任何
Claude Code、Codex 或 Pi 会话：[在浏览器里试试](https://tracevista.pages.dev/)。

## 📚 文档

| 想要 | 看 |
|---|---|
| 了解起点怎么选、运行何时停止、怎样续跑 | [工作流程](docs/how-it-works.zh-CN.md) |
| 每轮跑多个候选，或演化一个种群 | [并行轮次](docs/parallel-rounds.md)（英文） |
| 查某条命令、某项设置、声明格式，或档案里的某个文件 | [参考](docs/reference.zh-CN.md) |
| 在别的机器上跑会话，或用自己的方式评估 | [编写适配器](docs/writing-an-adapter.zh-CN.md) |
| 按运行速度给任务排名 | [按速度排名的任务](docs/timing-tasks.zh-CN.md) |

## 📄 许可证

以 [MIT 许可证](LICENSE) 发布。
