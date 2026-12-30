# AND Skills

**更高质量，又快又省。**

AND Skills 是一套 Agent 原生开发方法论（Agent-Native Development）。它帮助 AI 提前发现需求遗漏，用反例检验实现，把修过的问题变成回归测试。目标是比普通 AI 开发交付更可靠、更易维护的软件，同时减少等待和 Token 消耗。

你定目标和授权范围。用 [`$and-init`](skills/and-init/SKILL.md) 规划新项目，用 [`$and-upgrade`](skills/and-upgrade/SKILL.md) 改进已有流程或升级项目中的 AND Skills。

## 如何做到

- **[提前发现错误](methodology/methodology.md#quality)。** 把已知错误变成设计约束或回归用例。独立 QA 默认在自测后集中复核，复杂契约提前找反例，强制前审照旧。
- **[按需并发](methodology/methodology.md#roles)。** 简单改动由主 Agent 完成。接口稳定后可并行开发，出现重复调查或互相等待就收拢分工。
- **[分层记忆](methodology/methodology.md#memory)。** 从任务直达规则、实现和回归用例。已知位置直接读，独立资料一起取，变化后只补缺口。
- **[增量复验](methodology/methodology.md#retest)。** 重验失败场景、正常对照和受影响部分。逐项核实后复用有效证据，影响不明则完整回归。

安全优先，质量高于速度和成本。用同等条件下的缺陷、回归与后续修改检验质量，再比较[完整周期与所有 Agent 的 Token](methodology/methodology.md#cost)，计入派工、复验和返工。

[开发方法论](methodology/methodology.md) · [三阶段交付](methodology/methodology.md#workflow) · [版本差异清单](methodology/methodology.md#changes) · [MIT](LICENSE)

## 安装

在 Codex 中复制所需的安装指令。两个 Skill 可以单独安装，也可以一起使用。

**全新项目**

```text
请用 $skill-installer 安装以下 Skill，并告诉我安装结果。
https://github.com/xl9211/and-skills/tree/main/skills/and-init
```

**已有项目或版本升级**

```text
请用 $skill-installer 安装以下 Skill，并告诉我安装结果。
https://github.com/xl9211/and-skills/tree/main/skills/and-upgrade
```

<details>
<summary>固定版本安装与本地使用</summary>

对应标签发布后，可将上面的主分支地址替换为固定版本地址。以 4.1.0 为例。

- `https://github.com/xl9211/and-skills/tree/v4.1.0/skills/and-init`
- `https://github.com/xl9211/and-skills/tree/v4.1.0/skills/and-upgrade`

本地安装时，将 `skills/and-init/` 或 `skills/and-upgrade/` 完整目录交给工具的技能加载器，保留 `references/`。工具不支持 Skill 时，可直接使用[方法论文档](methodology/methodology.md)。

</details>

## 在目标项目中使用

在目标项目目录打开会话，复制下面对应的提示词。**两个 Skill 默认只出方案。** 确认后，可在同一会话中指定实施范围。开发、合并和部署可以一次授权，也可以分别授权。

### 1. 全新项目

只有想法、设计稿、空仓库或脚手架时，用 `$and-init` 明确首版做什么、怎么开发、怎样算完成。

```text
使用 $and-init 规划一个离线记账 App。首版只需录入支出和查看月度汇总。
请集中提出影响首版的关键问题，等我回答后给出初始化方案。
列出首个开发任务和验收样例，说明哪些决定值得记住，后续会话如何按需读取。暂不实施。
```

### 2. 已有项目

已有代码和团队规范时，用 `$and-upgrade` 引入 AND，也可以只解决一个具体问题。

```text
使用 $and-upgrade 评估当前项目。前后端分仓开发，经常互相等待，新会话又反复读取相同文档。
请找出可以并行的工作、需要先确认的接口，以及可以按需加载的上下文。
保留现有 PR 审批和必测项，给出最小调整方案，说明如何对比遗漏、返工、交付耗时和总 Token 消耗。暂不实施。
```

### 3. 在项目中升级 AND Skills

**更新本机 Skill 包不会自动改变项目规则。** 先确认本机已安装目标版本，再用 `$and-upgrade` 比较项目实际采用的版本与目标版本。

```text
使用 $and-upgrade 评估当前项目如何升级到本机已安装的 AND Skills 版本。
核实项目实际采用的版本，合并跨版本差异，保留本地定制和有效验收结果。
只列出必要改动、需要补验的项目、启用与回退步骤。没有差距就直接说明。暂不实施。
```

例如，从 4.0.0 升到 4.1.0，抽一项高耗任务，核对独立复审的时机、上下文和重复验证，再用漏测、旧审批等反例检查能否阻断。只补实际缺口。详见[三步升级指南](skills/and-upgrade/references/changes.md)。

## 维护与验收

两个包当前版本为 `4.1.0`。公共规则统一维护在 [methodology/methodology.md](methodology/methodology.md)。各包独立维护入口、界面元数据、问答和应用指南。

发布新版本前，在方法论第 1.6 节追加版本差异，更新两个入口的版本号和 README 安装示例。在仓库根目录使用 Python 3.9 或更高版本执行以下命令。

```sh
python3 scripts/sync_methodology.py
python3 scripts/sync_methodology.py --check
python3 tests/check_package.py
```

第一条命令将完整方法论和短版升级指南同步到两个包。后两条检查文件一致性、版本衔接、链接和独立安装包的完整性。

[行为验收场景](tests/scenarios.md) · [4.1.0 本地验收记录](tests/acceptance-v4.1.0.md)

## 许可

[MIT License](LICENSE) · xl9211
