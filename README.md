# AND Skills

**Agent-Native Development · Agent 原生开发方法论**

*Build software the agent-native way.*

从第一个想法，到持续演进的软件系统，让 Agent 成为开发的主要执行者。人决定目标、业务取舍和授权范围，Agent 在授权范围内负责实现、验证与交付。

## 选择适合你的 Skill

| | 新项目 | 已有项目 |
|---|---|---|
| 调用 | [`$and-init`](skills/and-init/SKILL.md) | [`$and-upgrade`](skills/and-upgrade/SKILL.md) |
| 起点 | 想法、需求、设计稿、空仓或脚手架 | 有需要保留的业务成果、开发流程，或已采用 AND |
| 解决的问题 | 从第一天怎样开发，第一项任务怎样验收 | 哪些做法有效，哪里需要调整，如何安全切换 |
| 交付 | [初始化方案与首项任务](skills/and-init/references/initialization.md) | [能力差距、迁移与回退方案](skills/and-upgrade/references/upgrade.md) |

判断时先问“这次要保留并继续演进哪些已有成果？”已有产品增加模块通常用升级入口。旁边新建的独立产品可用初始化入口。实验代码去留不明时先确认。

**默认只交付方案。** 可只在对话中输出，也可明确要求保存 Markdown。安装或调用不会搭建工程、运行测试、创建工作树、启动其他 Agent 或启用开发模式。确认方案后，可在原会话中另行指定实施范围。

[AND 第 4 版方法论](methodology/methodology.md) · [工作区与多仓](methodology/methodology.md#repositories) · [工作机制验收](methodology/methodology.md#mechanisms) · [行为验收](tests/scenarios.md) · [3.3.0 本地验收记录](tests/acceptance-v3.3.0.md) · [MIT](LICENSE)

### 3.3.0 如何精简复杂功能开发

初始化或升级时，根据使用场景确定[项目阶段](methodology/methodology.md#maturity)，从探索验证（P1）、内部开发（P2）到正式运营（P3）。每项工程任务再按最高实际风险选择[开发等级](methodology/methodology.md#levels)。局部调整用 L1，独立功能用 L2，跨模块变更用 L3，关键风险用 L4。内部原型修改真实账户权限也按 L4 处理。

- **一份任务摘要贯穿五个阶段。** 开发准备、实现与自测、独立 QA 与修复、整合与合并、交付与收尾共享已确认方案、版本和证据位置。批量执行确定性检查，按需展开异常。
- **独立判断，按项复验。** QA 先从需求确定判据，再核验可信记录。修复后重跑原失败、成功对照和受影响项。其他项按[证据复用条件](methodology/methodology.md#retest)核对。影响不明则完整回归，旧审批不自动继承。
- **统计整个任务。** [Token 软预算](methodology/methodology.md#cost)覆盖主会话、派工、复核与重试。超出时排查重复工作，保留强制测试、授权与审批。见[双模块开发和 QA 对照](tests/acceptance-v3.3.0.md)。

### 如何选择执行模式

项目采用方案后，主 Agent 在接收需求时按**当前要交付的结果**选模式。首次和切换时用一句话说明理由。写入前核对权限、版本、位置和冲突。团队可采用默认的智能选择策略，也可要求严格隔离或自定义直写范围。

| 用户需求 | 执行模式 | 项目中的处理 |
|---|---|---|
| “先讨论续借规则” | 只读 | 在对话中回答，不登记写入、不建分支 |
| “把方案保存下来，等我确认” | 轻量文档写入 | 项目允许时串行写主干，确认后按授权单独提交方案 |
| “按确认的方案开发” | 隔离开发写入 | 重新准入，从确认基线建或复用一次任务分支和工作树，相关文档随代码合入 |

受保护索引、执行规则和混合变更遵守项目隔离与评审要求。目录迁移冲突时整项等待。升级 Skill 不会自动改变已有项目的入口、脚本或审批策略。

默认先交付简版或差异，完整方案保留十节模板。实施时可裁剪[项目日常入口](methodology/methodology.md#daily)，日常只补读相关内容，按实际影响验证。机制变化才针对性演练，项目强制检查与独立审批始终保留。简版方案生成的历史数据见[3.2.0 同题用量对照与限制](tests/acceptance-v3.2.0.md)。

### 文档治理与安全收尾

- [文档与记忆](methodology/methodology.md#memory)分别规划。新项目按需增加主题，已有项目复用现有入口。新建目录各层统一用小写英文，多词用短横线，文件名和正文可用中文。例如 `docs/development/order-management/退款处理.md`。
- [历史迁移](methodology/methodology.md#initialization)先列出路径映射、引用和恢复办法。[日常维护](methodology/methodology.md#governance)按影响更新原文，普通验证沿用已有记录，关键失败和复验证据长期保留。
- [合并后收尾](methodology/methodology.md#cleanup)只针对刚完成的受管任务。项目已授权时，检查通过后自动移除临时工作树和获准清理的本地分支。存在占用、未保存成果或归属疑问时保留现场并报告。

## 1. 安装

两个包可分别安装，也可同时使用。本地安装时请将所需的完整目录 `skills/and-init/` 或 `skills/and-upgrade/` 交给工具的技能加载器，保留各自的 `references/`。安装路径、符号链接支持和重新加载方式依工具而定。

从 GitHub 主分支安装时，按需求选择一组复制到 Codex。

**新项目**

```text
请用 $skill-installer 安装这个 Skill，并告诉我安装结果。
https://github.com/xl9211/and-skills/tree/main/skills/and-init
```

**已有项目**

```text
请用 $skill-installer 安装这个 Skill，并告诉我安装结果。
https://github.com/xl9211/and-skills/tree/main/skills/and-upgrade
```

固定版本安装需等对应标签发布。以 3.3.0 为例，将上方地址替换为对应的版本目录。

- `https://github.com/xl9211/and-skills/tree/v3.3.0/skills/and-init`
- `https://github.com/xl9211/and-skills/tree/v3.3.0/skills/and-upgrade`

没有 Skill 支持时，也可单独使用[方法论文档](methodology/methodology.md)，按第一节选择入口。

## 2. 在目标项目使用

### 从一个想法开始

```text
使用 $and-init 为我规划一个个人记账 App。我一个人开发，希望能离线使用。
先集中问我影响首版的关键问题，等我回答后再输出完整方案，暂不实施。
```

方案围绕首个可观察结果安排技术、目录、测试和权限。小项目可从一个人、一个 Agent 和一份入口开始。出现并行写入、跨仓依赖或高风险操作时，再评估需要增加的机制。[查看初始化问答](skills/and-init/references/interview.md)。

### 把已有项目升级为 Agent 原生开发模式

```text
使用 $and-upgrade 评估当前工作区。接口和客户端分别提 PR，保留人工审批。
我们跨机器工作，禁止保存长期记忆。按推荐值在对话里直接出稿，不写文件。
```

方案核对已有规则、代码、工作树、知识与验收记录。按实际依赖安排统一准入、隔离、联合验收和部分合并失败后的恢复。[查看升级问答](skills/and-upgrade/references/interview.md)。

### 已在使用 AND

```text
使用 $and-upgrade 对照安装包中的方法论和项目实际规则。
保留已验证的做法，列出缺口、最小改动、回退及复验范围。只出方案。
```

例如，桌面端和手机端都需要测试，两条桌面端成功记录仍然缺少手机端证据。若审批只覆盖接口改动，也要核实客户端的应审范围。方案单列验证结果、剩余风险接受和启用决定。

### English

```text
Use $and-init to plan a new offline reading tracker. Ask one focused round of questions first.
Use $and-upgrade to assess our existing workflow and preserve PR approvals. Plan only.
```

## 3. 从旧版迁移

3.0.0 将 `and-plan` 更名为 `and-upgrade`，新增 `and-init`。升级开发模式与更新本机 Skill 包是两个独立操作。

1. 找到旧安装，核对是本地副本还是链接。先保存本地定制与旧版来源。若链接直接指向当前克隆的 `skills/and-plan`，切换到 3.0.0 前先备份链接目标的内容和定制。
2. 安装所需新包，核实各自的名称、版本和默认提示。更新调用示例、脚本及本地链接，重新加载后试用。核对新包可用后停用旧入口，避免重复匹配。不要覆盖未知安装或删除链接指向的项目。
3. 已有方案、项目业务代码与在用规则保持原样。如需退回，恢复旧安装或使用 [v2.3.0 固定目录](https://github.com/xl9211/and-skills/tree/v2.3.0/skills/and-plan)。旧的 `main/skills/and-plan` 路径在更名后失效。更早的安装可先查阅 [2.3.0 迁移说明](https://github.com/xl9211/and-skills/blob/v2.3.0/README.md)。

## 4. 维护与验收

两个包统一使用版本 `3.3.0`。公共原则和通用工作机制只编辑 `methodology/methodology.md`。两个包中的同名文件是随包分发的完整副本，使用者无需运行脚本。各包独立维护入口、界面元数据、问答及应用指南。

在仓库根目录使用 Python 3.9 或更高版本。

```sh
python3 scripts/sync_methodology.py
python3 scripts/sync_methodology.py --check
python3 tests/check_package.py
```

第一条将权威文件同步到两个包，后两条只检查。改动版本时同步更新权威文件、两个入口和本文安装示例。按[行为场景](tests/scenarios.md)复核，记录候选与证据，区分实际首答、续问和未覆盖项。提交、标签及发布分别按授权操作。

## 许可

[MIT License](LICENSE) · xl9211
