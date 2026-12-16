# vibe-code 经验与技巧

> 与 `skills/` 平行的内容库：这里沉淀的是 vibe coding（用 AI 写代码）的**可复用 prompt 模板**与**实战经验**。它们不是 agent 技能，不经过插件加载，而是直接可读、可复制到任意会话的文档。

## 🧭 场景导览 / Quick Start

| 想解决 | 先看 |
|--------|------|
| 需求说不清、AI 抢跑 | [goal-mode](prompts/goal-mode.md) · [reckoning-first](prompts/reckoning-first.md) · [issue-style-task](prompts/issue-style-task.md) |
| AI 乱改乱加、堆屎山 | [execution-discipline](prompts/execution-discipline.md) · [convergence-review](prompts/convergence-review.md) · [karpathy-guidelines](prompts/karpathy-guidelines.md) |
| 代码腐化、长任务失控 | [ai-code-evolution](experience/ai-code-evolution.md) · [module-split-by-change](experience/module-split-by-change.md) · [git-knowledge-loop](experience/git-knowledge-loop.md) |
| 做完了、不知道怎么继续打磨 | [ai-ux-audit](prompts/ai-ux-audit.md)（六维走查）· [ux-motion-polish](prompts/ux-motion-polish.md)（体验 + 动效两把深钻） |
| 界面丑、没呼吸感、动效廉价 | [design-restraint](prompts/design-restraint.md) · [ux-motion-polish](prompts/ux-motion-polish.md)（动效）· [ai-ui-styling](experience/ai-ui-styling.md) · [perceived-performance](experience/perceived-performance.md) |
| 上下文爆掉、配置不稳 | [context-management](experience/context-management.md) · [codex-team-and-iteration](experience/codex-team-and-iteration.md) |
| 指令/技能越堆越多，不确定哪些真有用 | [instruction-ablation](prompts/instruction-ablation.md)（消融审计：三分类盘点 + 盲法 A/B/C 实验，默认删） |
| 想搭完整 AI 工程流水线 | [ai-reliable-engineering](experience/ai-reliable-engineering.md) · [agent-friendly-workflow](experience/agent-friendly-workflow.md)（E2E 环境 + Review）· [codex-skills-trio](experience/codex-skills-trio.md) |
| 概念读不懂 / 讲不清 | [concept-fable](prompts/concept-fable.md)（寓言讲透研究生级概念） |
| 想把经验抄给团队 / 带新人 | [best-practices](experience/best-practices.md)（20 条总纲 + 可粘贴版） |
| 想建立 Agent 工作哲学 | [eight-agent-principles](experience/eight-agent-principles.md)（8 原则）· [ai-coding-operator-principles](experience/ai-coding-operator-principles.md)（质量跟操控者走，Joway 7 条） |
| 我给 AI 写了功能/修了 bug 要验证 | [business-testing-rules](prompts/business-testing-rules.md)（测试该怎么写）· [playwright-scripted-testing](prompts/playwright-scripted-testing.md)（别让 AI 点页面，让它写脚本）· [codex-skills-trio](experience/codex-skills-trio.md)（agent-browser） |

## prompts/ — 可复用 Prompt 模板

### 🎯 需求对齐与任务拆解

| 模板 | 用途 |
|------|------|
| [goal-mode.md](prompts/goal-mode.md) | goal 模式：先确认需求 → 出验收清单 → 开发 → 实际运行逐项验证。做任何"要开发一个项目"的起点。 |
| [reckoning-first.md](prompts/reckoning-first.md) | 「先梳理我的意见，理解意图，再设计动工方案」：口喷一大段需求后对齐再用，治 AI 抢跑返工。 |
| [issue-style-task.md](prompts/issue-style-task.md) | 把任务写得像 GitHub Issue：目标 + 范围 + 参考 + 限制 + 验收，用具体上下文让 Codex 稳定执行。 |
| [deep-thinking.md](prompts/deep-thinking.md) | 深度思考：钢人论证 / 假设检查，让 AI 先问对问题、再给答案。 |

### 🛡️ 执行纪律与质量门禁

| 模板 | 用途 |
|------|------|
| [execution-discipline.md](prompts/execution-discipline.md) | 执行纪律：按 PRD 拆单落盘、主 Agent 串行(禁分支/并行)、每条 Codex Review 门禁(最多3遍)、禁止过度设计。 |
| [karpathy-guidelines.md](prompts/karpathy-guidelines.md) | Karpathy 四条编码纪律（先想再写 / 简单优先 / 外科手术式改动 / 目标驱动执行），整段可粘进 CLAUDE.md / AGENTS.md。治「改 A 顺手重构 B」「修 bug 加三个抽象层」「说做完了但没法验证」。 |
| [convergence-review.md](prompts/convergence-review.md) | 「多轮修改后的收敛复核」强制规则：治 AI 改 bug 留下临时分支/兜底/死代码的屎山，可写入 AGENTS.md/CLAUDE.md。 |
| [playwright-scripted-testing.md](prompts/playwright-scripted-testing.md) | 让 Agent 写 Playwright 脚本而非自己点页面：Agent=脚本作者,runner=执行。省 token、可回归,规则贴 AGENTS.md/CLAUDE.md。 |
| [business-testing-rules.md](prompts/business-testing-rules.md) | 业务项目怎么写测试 6 条：测行为不测实现 / 先 BDD 场景 / 禁 mock / 重 E2E 分级 / 盯失败路径 / 规则写成 lint。治 AI 写的脆弱测试。 |

### 🎨 设计方向

| 模板 | 用途 |
|------|------|
| [ux-motion-polish.md](prompts/ux-motion-polish.md) | 两条实战 Prompt：**体验走查**（复杂留给系统，八条原则：系统能判断的不留给用户 / 此刻没用的不出现 / 按下去有回应再按能收回…）与**动效打磨**（按"状态变化"枚举找问题，不是按部件列；七条标准：解释发生了什么 / 一套语言 / 跟手可打断 / 量过再交付）。 |
| [ai-ux-audit.md](prompts/ai-ux-audit.md) | AI 产品走查提示词：PM+UX+设计师三位一体，六维度（信息架构/用户流程/操作效率/反馈机制/视觉层级/组件一致性）截图走查，高危交子 Agent 修、其余只出方案。目标是行业顶级，不是"能用就行"。 |
| [design-restraint.md](prompts/design-restraint.md) | 设计克制三原则：字重对比（标题粗/正文细淡）、极致留白（1.5x）、90% 中性色+10% 单一强调色。治 AI 界面喧闹粗糙。 |

### 🧠 上下文与工程规范

| 模板 | 用途 |
|------|------|
| [instruction-ablation.md](prompts/instruction-ablation.md) | 指令文本的消融审计：三分类（复述代码→删 / 可机制化→转 lint / 判断性→留），先转机制再删文字，再按预登记规则跑盲法 A/B/C 消融实验实证去留。每条实验设计都对应一种真实翻车（偷读、改标准、自评自夸）。 |
| [refactor-agents.md](prompts/refactor-agents.md) | 按渐进式披露原则重构 AGENTS.md，把大而全的指令拆成根文件 + 分类文件。 |
| [commit-message.md](prompts/commit-message.md) | Commit Message 规范（WHY 化）：大改动补 why Body、极重要的补 Decision 块，可写入 AGENTS.md/CLAUDE.md。 |

### 📖 概念理解与表达

| 模板 | 用途 |
|------|------|
| [concept-fable.md](prompts/concept-fable.md) | 概念寓言（Amanda Askell）：挑一个研究生级概念，先写寓言、结尾才揭晓，再逐条对照隐喻。治"百科腔解释"与"以为自己懂了"。 |

## experience/ — 实战经验

### 🏗️ 代码质量与架构

| 经验 | 要点 |
|------|------|
| [ai-code-evolution.md](experience/ai-code-evolution.md) | AI 时代代码不腐化：架构沉淀、单测覆盖'想当然'坑、Bug 留回归测试+规则、Rules 按模块拆、少加无用功能、GitHub Actions 兜底、流程卡点 AI 自验。 |
| [module-split-by-change.md](experience/module-split-by-change.md) | 模块按'什么会变'分、不按流程分：降低耦合、缩小 AI 改动上下文，判断标准=一个需求只动一个模块。 |

### 🔄 上下文与知识管理

| 经验 | 要点 |
|------|------|
| [context-management.md](experience/context-management.md) | 上下文管理：稳定内容前置吃满 prompt cache、长任务压缩上下文、按需加载 MCP、保持配置稳定。 |
| [git-knowledge-loop.md](experience/git-knowledge-loop.md) | 基于 Git 的知识循环：commit-context(对话+决策写进commit) / distill-module(蒸馏决策史) / map-module(对抗性验证旧代码) + AGENTS.md 渐进式披露。 |
| [codex-team-and-iteration.md](experience/codex-team-and-iteration.md) | Codex 团队化协作：持久子代理团队(全局 agents.md)、快速迭代期优先级控制(项目级 agents.md)、侧边聊天不污染主上下文。 |

### 🎨 前端体验与设计

| 经验 | 要点 |
|------|------|
| [perceived-performance.md](experience/perceived-performance.md) | 前端"感知性能"10 招：不提高后端性能，也能让体验"变快"。 |
| [ai-ui-styling.md](experience/ai-ui-styling.md) | 让 AI 生成的软件不丑：喂一张配色规范图，让它重配色。 |

### ⚙️ 工作流与 Codex 生态

| 经验 | 要点 |
|------|------|
| [eight-agent-principles.md](experience/eight-agent-principles.md) | Skill 将死方法论永生：8 原则（第一性原理/对抗审查/消融实验/奥卡姆剃刀/列不自信点/独立思考/批判思维/高内聚低耦合），每点附可直接粘贴的 Prompt 表达。 |
| [ai-coding-operator-principles.md](experience/ai-coding-operator-principles.md) | AI Coding 操控者原则（Joway 7 条）：质量高于速度、巴菲特Skill判断、少命令多提问(哪些)、控制设计不控代码、选择性兼容、AI Review 人工过滤、保持勤奋。 |
| [agent-friendly-workflow.md](experience/agent-friendly-workflow.md) | Agent 友好工作流（黄同学）：5 个思维快捷键 Prompt(第一性原理/对抗审查/消融/奥卡姆/高内聚)、日常六步流、Agent 友好端到端测试环境(四件事+CLI化)、Review 四条。 |
| [ai-reliable-engineering.md](experience/ai-reliable-engineering.md) | AI 可靠系统工程三环：目标对齐(苏格拉底式需求获取) / 路径探索(四维权衡+probe+ADR) / 循迹前行(变更追溯+最小E2E验收)。 |
| [codex-skills-trio.md](experience/codex-skills-trio.md) | Codex 三件套 Skills：planning-with-files(长任务外部记忆) / karpathy-guidelines(约束别乱改，完整版见 [prompts/karpathy-guidelines.md](prompts/karpathy-guidelines.md)) / agent-browser(写完自验网页) + 适用场景与第三方 Skill 避坑。 |
| [codex-config.md](experience/codex-config.md) | Codex 5.6 专业设置：固定模型 + Reasoning Effort、任务 Profile、项目级配置、Lifecycle Hooks。 |
| [best-practices.md](experience/best-practices.md) | **总纲：AI 编码 20 条规则**，按需求 / 规则 / 编码 / 排查 / 审查 / 发布 / 复盘七个阶段排布，含可整段粘贴进 AGENTS.md 的精简版。附 `/better-harness`、业务术语表两个日常动作。 |

## 相关板块

- [第三方仓库索引](../ai-repos/README.md)提供工具选型和使用说明。
- [技能选择与安装](../README.md#按任务选择技能)列出可安装的技能及各自的职责。
- [项目维护约定](../docs/project.md)说明文章、插件与评测的归属。
