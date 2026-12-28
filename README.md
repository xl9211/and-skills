# AND Skills

**Agent-Native Development (AND) · Agent 原生开发方法论**

*Build software the agent-native way.*

AND Skills 是一套基于 AND 的开源 Skills 工具集。人确定目标、业务取舍和授权范围，Agent 在这个范围内负责从理解需求到验证交付的工作。单个 Agent 就可以按这套方法开发。任务需要独立复核或并行调查时，再引入其他协作者。

当前提供 **[`and-plan`](skills/and-plan/SKILL.md)**。它读取目标项目的约定和代码，集中询问需要你决定的问题，生成一份可评审的 **Agent 原生开发实施方案**。它只交付方案，支持仅在对话中输出。安装和调用均不会启用开发流程、启动子 Agent、创建分支或部署服务。

[完整方法论](skills/and-plan/references/methodology.md) · [仓库边界](skills/and-plan/references/methodology.md#repositories) · [工作机制验收](skills/and-plan/references/methodology.md#mechanisms) · [个性化问答](skills/and-plan/references/interview.md) · [验收场景](tests/scenarios.md) · [MIT](LICENSE)

## 1. 安装 and-plan

在 Codex 中复制下面两行。

```text
请用 $skill-installer 安装这个 Skill，并告诉我安装结果。
https://github.com/xl9211/and-skills/tree/main/skills/and-plan
```

[安装目录链接](https://github.com/xl9211/and-skills/tree/main/skills/and-plan)指向包含 `SKILL.md` 的文件夹。需要可复现版本时，把网址中的 `main` 换为已发布的版本标签。安装指定版本 2.3.0 时使用 `https://github.com/xl9211/and-skills/tree/v2.3.0/skills/and-plan`。

其他工具如只支持本地安装，请获取仓库并将整个 `skills/and-plan/` 目录交给其技能加载器，保留 `references/`。实际安装方式和重新加载步骤依工具而定。无 Skill 支持时，可直接下载[方法论文档](skills/and-plan/references/methodology.md)，附给能读取项目的助手。

## 2. 在目标项目调用

**先问再写**

```text
使用 $and-plan 为当前项目制定 Agent 原生开发实施方案。
先查看项目，再一次问完需要我决定的问题。确认后输出实施方案，暂不实施。
```

**按现有约束直接出稿**

```text
使用 $and-plan 按推荐值直接出稿。
我们在多台机器工作，所有代码都走 PR，不允许保存长期记忆。
请在对话中给出完整方案，不写文件。
```

**多仓工作区**

```text
使用 $and-plan 为这个工作区制定方案。接口和客户端分别合并，我们也会从子仓和独立 Worktree 开始开发。
请说明怎样联合验收、处理部分合并失败，以及如何确认新会话会自行遵循项目规则。只出方案。
```

**English**

```text
Use $and-plan to inspect this repository and propose an Agent-Native Development rollout plan in English.
Ask one focused round of questions first. Keep existing review requirements. Do not implement.
```

## 3. 会得到什么

| 要做的决定 | 方案中的具体内容 |
|---|---|
| 谁来决定和执行 | 人保留哪些决定、主 Agent 能独立完成什么、何时暂停并交还决策权 |
| 中断后谁能接手 | 如何核实任务归属、移交写入权，以及原会话失联时如何保护已有成果 |
| 谁来复核 | 选择独立 QA 或人工评审，逐项核对应审变更、审批人和批准范围 |
| 什么可以并行 | 区分私有输出、共享读写和业务依赖，遇到冲突时暂停、重查和恢复 |
| 知识如何延续 | 通过单问、合问及异常输入验证关键规则和例外。按项目要求选择分层记忆或无持久化方案 |
| 如何管理多个 Git 仓库 | 仓库与入口清单、跨仓任务范围、分仓隔离、联合验证的版本组合、部分合并失败后的恢复 |
| 新工作区如何使用 | 入口缺失时谁在写入前检查，如何确认编辑器、命令和构建输出的实际位置 |
| 如何验证工作机制 | 估算演练批次、会话数和成本，区分首答、续问、组件和人工证据，分别记录验收结论、风险接受和启用决定 |
| 怎样安全交付 | 从完整差异推导必测范围，核对实际执行的用例和对象、证据及审批，明确合并与发布权限、失败退出办法 |

例如，个人项目只用一个 Agent 时，方案可以约定由人确认订单状态的业务含义，Agent 更新接口、调用方和回归测试，独立维护者审核后合并。下一次会话从已确认的规则与测试恢复上下文。

若开启多个会话，一项任务要改订单状态含义，另一项要显示这个新状态。即使它们修改不同文件，后者仍然需要等待。独立的帮助页排版可以继续。前置任务合并后，后者先检查已有成果，可能只需补测试。

假设发货改动要求桌面端和手机端都通过检查。报告里的两条成功记录如果都是桌面端，手机端仍待验证。即便两端都通过了测试，若审批仅覆盖接口变更，仍需补齐项目要求的客户端审批。

完整方案分十部分。最后一部分说明如何验证规则真正生效，区分指令引导、程序检查、强制阻断与人工复核。实际演练留到实施获准后执行。

Skill 会优先复用仓库约定。遇到新项目、无 Git、无法委派或不能访问历史记录时，会说明信息缺口并给出替代做法。

## 4. 维护和升级

从 [v1.0.0](https://github.com/xl9211/and-skills/tree/v1.0.0) 迁移时，按上方新目录安装 `and-plan`，把调用改为 `$and-plan`。旧副本不会自动改名。保留本地定制并核对新版本后，可在工具中停用旧副本，避免重复匹配。已有仓库克隆可在仓库根目录运行 `git remote set-url origin https://github.com/xl9211/and-skills.git`。

安装目录包含入口、界面元数据、两份参考资料和 MIT 许可，无需额外运行服务或模型。当前 Skill 版本为 `2.3.0`，采用第 3 版方法论。方案可复用项目已有的启动工具、身份管理和 CI。缺少这些能力时，写明由谁检查、如何人工交接和哪些结果仍待验证。

- 修改选择条件或交付边界时，编辑 `skills/and-plan/SKILL.md`。
- 修改个性化配置时，编辑 `references/interview.md`。修改开发流程时，编辑 `references/methodology.md`。两者都在 Skill 目录内。
- 发布前从仓库根目录运行 `python3 tests/check_package.py`，按 [验收场景](tests/scenarios.md) 做一次行为复核。更新入口中的版本及本页版本示例，在通过验证的提交上创建新版本标签。
- 使用者升级时，先保留本地改动，再通过工具更新或重新安装目标版本。已安装副本不会因本仓库提交而自动同步。

## 许可

[MIT License](LICENSE) · xl9211
