# Multi-Agent Dev Plan · 多 Agent 协同开发方案

把一个已有仓库交给 Agent，得到一份可以评审的 **Markdown 实施方案**。适合想让几个任务同时推进，又要避免重复修改、知识丢失和验收遗漏的个人开发者与团队。

**默认只出方案。** 安装这个 Skill 不会启动子 Agent、创建分支、部署服务或把项目变成多 Agent 系统。使用时先只读调查，默认只写用户要求的方案文档。也可以要求完全不落盘。

[查看 Skill](skills/multi-agent-dev-plan/SKILL.md) · [问答规则](skills/multi-agent-dev-plan/references/interview.md) · [完整方法论](skills/multi-agent-dev-plan/references/methodology.md) · [MIT](LICENSE)

## 1. 安装

在支持从 GitHub 安装 Agent Skills 的工具中发送下面这句话。Codex 用户可直接复制整段。

```text
请用 $skill-installer 安装这个 Skill，并告诉我安装结果。
https://github.com/xl9211/multi-agent-dev-plan/tree/main/skills/multi-agent-dev-plan
```

[安装目录链接](https://github.com/xl9211/multi-agent-dev-plan/tree/main/skills/multi-agent-dev-plan)指向包含 `SKILL.md` 的文件夹。需要可复现版本时，把网址中的 `main` 换为已发布的版本，例如 [v1.0.0](https://github.com/xl9211/multi-agent-dev-plan/tree/v1.0.0/skills/multi-agent-dev-plan)。

其他工具如只支持本地安装，请获取仓库并将整个 `skills/multi-agent-dev-plan/` 目录交给其技能加载器，保留 `references/`。实际安装方式和重新加载步骤依工具而定。无 Skill 支持时，可直接下载[方法论文档](skills/multi-agent-dev-plan/references/methodology.md)，附给能读取项目的助手。

## 2. 在目标项目调用

**先问再写**

```text
使用 $multi-agent-dev-plan 为当前项目设计多 Agent 协作流程。
先查看项目，再一次问完需要我决定的问题。确认后输出实施方案，暂不实施。
```

**按现有约束直接出稿**

```text
使用 $multi-agent-dev-plan 按推荐值直接出稿。
我们在多台机器工作，所有代码都走 PR，不允许保存长期记忆。
请在对话中给出完整方案，不写文件。
```

**English**

```text
Use $multi-agent-dev-plan to inspect this repository and propose a rollout plan in English.
Ask one focused round of questions first. Keep existing review requirements. Do not implement.
```

## 3. 会得到什么

| 要做的决定 | 方案中的具体内容 |
|---|---|
| 谁来做 | 每个任务的主 Agent、独立 QA，以及值得临时委派的工作 |
| 什么可以并行 | 从真实代码、共享接口和数据依赖推导任务范围，遇到冲突时暂停、重查和恢复 |
| 知识如何延续 | 允许的历史资料、Markdown 分层记忆、读取预算、更新与归档策略，或无持久化方案 |
| 怎样安全交付 | 隔离测试、合并与发布权限、试点样例、可观察的验收条件、失败退出办法 |

例如，一项任务要改订单状态含义，另一项要显示这个新状态。即使它们修改不同文件，后者仍然需要等待。独立的帮助页排版可以继续。前置任务合并后，后者先检查已有成果，可能只需补测试。

Skill 会优先复用仓库约定。遇到新项目、无 Git、无法委派或不能访问历史记录时，会说明信息缺口并给出替代做法。

## 4. 维护和升级

这个仓库独立维护技能本身。安装目录包含入口、界面元数据、两份参考资料和 MIT 许可，无需额外运行服务或模型。当前 Skill 版本为 `1.0.0`，采用第 2 版方法论。

- 修改选择条件或交付边界时，编辑 `skills/multi-agent-dev-plan/SKILL.md`。
- 修改个性化配置时，编辑 `references/interview.md`。修改开发流程时，编辑 `references/methodology.md`。两者都在 Skill 目录内。
- 发布前从仓库根目录运行 `python3 tests/check_package.py`，按 [验收场景](tests/scenarios.md) 做一次行为复核。更新入口中的版本及本页版本示例，在通过验证的提交上创建新版本标签。
- 使用者升级时，先保留本地改动，再通过工具更新或重新安装目标版本。已安装副本不会因本仓库提交而自动同步。

## 许可

[MIT License](LICENSE) · xl9211
