# AND Skills

**让 AI 开发又快又省。**

AND Skills 是一套 Agent 原生开发方法论（Agent-Native Development），目标是在保证质量和安全的前提下，用更少的 Token 更快交付软件。

你定目标和授权范围。用 [`$and-init`](skills/and-init/SKILL.md) 规划新项目，用 [`$and-upgrade`](skills/and-upgrade/SKILL.md) 改进已有流程或升级项目中的 AND Skills。

## 怎么做到又快又省

- **[按需并发](methodology/methodology.md#roles)，减少等待。** 接口定好后，前后端可以并行开发。改一句文案，主 Agent 自己完成。只有节省的时间值得付出额外的 Token 和协调成本时，才在授权范围内启用多 Agent 协作。
- **[分层记忆](methodology/methodology.md#memory)，减少重复阅读。** 启用项目记忆后，Agent 先查全局索引和约束，再按任务读取相关领域的决策，必要时追溯原始证据。换个会话也能接着做。
- **[增量复验](methodology/methodology.md#retest)，减少重复测试。** 修复后重测失败场景、正常对照和受影响的部分，逐项核实后复用其他有效结果。影响不明时完整回归，保留必测项、独立复核和审批。

每次优化都在相同验收标准下比较**从需求到交付的总耗时**和**[所有 Agent 的 Token 总消耗](methodology/methodology.md#cost)**。派工、复验和返工都算在内。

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

对应标签发布后，可将上面的主分支地址替换为固定版本地址。以 3.7.0 为例。

- `https://github.com/xl9211/and-skills/tree/v3.7.0/skills/and-init`
- `https://github.com/xl9211/and-skills/tree/v3.7.0/skills/and-upgrade`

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
保留现有 PR 审批和必测项，给出最小调整方案，说明如何对比交付耗时和总 Token 消耗。暂不实施。
```

### 3. 在项目中升级 AND Skills

**更新本机 Skill 包不会自动改变项目规则。** 先确认本机已安装目标版本，再用 `$and-upgrade` 比较项目实际采用的版本与目标版本。

```text
使用 $and-upgrade 评估当前项目如何升级到本机已安装的 AND Skills 版本。
核实项目实际采用的版本，合并跨版本差异，保留本地定制和有效验收结果。
只列出必要改动、需要补验的项目、启用与回退步骤。没有差距就直接说明。暂不实施。
```

例如，从 3.6.2 升到 3.7.0，可用一次真实任务检查哪些工作值得并行、换会话后哪些依据能复用，以及如何统计总耗时和所有 Agent 的 Token。只补实际缺口。详见[三步升级指南](skills/and-upgrade/references/changes.md)。

## 维护与验收

两个包当前版本为 `3.7.0`。公共规则统一维护在 [methodology/methodology.md](methodology/methodology.md)。各包独立维护入口、界面元数据、问答和应用指南。

发布新版本前，在方法论第 1.6 节追加版本差异，更新两个入口的版本号和 README 安装示例。在仓库根目录使用 Python 3.9 或更高版本执行以下命令。

```sh
python3 scripts/sync_methodology.py
python3 scripts/sync_methodology.py --check
python3 tests/check_package.py
```

第一条命令将完整方法论和短版升级指南同步到两个包。后两条检查文件一致性、版本衔接、链接和独立安装包的完整性。

[行为验收场景](tests/scenarios.md) · [3.7.0 本地验收记录](tests/acceptance-v3.7.0.md)

## 许可

[MIT License](LICENSE) · xl9211
