# w-skills

按工作目标选用 Agent 技能，或查找可直接复用的提示词、工程经验与工具资料。

[安装技能](#安装技能) · [提示词与工程经验](vibe-code/README.md) · [开源工具索引](ai-repos/README.md) · [维护与验证](docs/project.md)

## 按任务选择技能

| 想完成的工作 | 入口 | 得到什么 |
| --- | --- | --- |
| 开工前审方案，合并前审代码 | [w-review](skills/w-review/SKILL.md) | 只读评审，列出证据、阻断项、可选改进和不确定之处 |
| 功能做完后重构，或整理多轮补丁 | [w-code-refactor](skills/w-code-refactor/SKILL.md) | 在保持行为的前提下逐步修改和验证。支持 full 和 cleanup 两种模式 |
| 把混合改动按目的分批提交 | [w-batch-commit](skills/w-batch-commit/SKILL.md) | Agent 分组并撰写消息，Python 脚本逐批提交。明确要求推送时，全部成功后一次推送并回读远端 |
| 为项目撰写或更新 README | [w-create-readme](skills/w-create-readme/SKILL.md) | 根据实际代码和使用方式编写，核实命令、路径与链接 |
| 项目交接、初始化或核查长期记忆 | [w-project-memory](skills/w-project-memory/SKILL.md) | 预览初始化、用 `walk` 检查交接路线，复核验收证据与版本。附 Python 3.9+ 脚本和模板 |
| 复盘协作过程、定位长记录中的卡点 | [w-retro](skills/w-retro/SKILL.md) | 默认只读，产出可核查的优化清单 |
| 制作技能、设计对照评测 | [skill-creator](skills/skill-creator/SKILL.md) | 创建或改进技能，组织样例、评分与比较 |

例如，想知道一项改动能否合并，用 `w-review`。已经决定要整理实现并运行测试，用 `w-code-refactor`。如果接手者不知道哪份验收标准有效，先用 `w-project-memory` 找到依据。

## 安装技能

在 Claude Code 中安装整个插件。

```text
/plugin marketplace add wuxiy/skills
/plugin install w-skills@w-skills
```

也可以只复制所需的 `skills/<名称>/` 整个目录。Claude Code 可使用项目级 `.claude/skills/` 或用户级 `~/.claude/skills/`。Codex 可使用 `~/.agents/skills/`。保留包内的脚本、参考资料、模板和许可，同一客户端只选一种安装来源。

安装后可以尝试下列请求。

> 用 w-review 审查这个方案，按影响列出必须补齐的验收条件，只给意见。

> 用 w-batch-commit 将本次功能和文档分批提交并推送，保留其他改动。

> 用 w-project-memory 只读检查当前项目的交接路线，核对有效规格、被测版本和下一步。

## 不安装插件也能使用的资料

| 需求 | 直接阅读 |
| --- | --- |
| 写清开发任务 | [按 Issue 描述范围与验收](vibe-code/prompts/issue-style-task.md) |
| 控制长期项目的文档和指令成本 | [整理 Agent 入口](vibe-code/prompts/refactor-agents.md) · [指令消融实验](vibe-code/prompts/instruction-ablation.md) |
| 保留关键技术取舍 | [Git 知识循环](vibe-code/experience/git-knowledge-loop.md) · [提交信息约定](vibe-code/prompts/commit-message.md) |
| 设计可复跑的测试 | [业务测试](vibe-code/prompts/business-testing-rules.md) · [Playwright 脚本](vibe-code/prompts/playwright-scripted-testing.md) |
| 查找更多场景或工具 | [完整场景导览](vibe-code/README.md) · [第三方仓库索引](ai-repos/README.md) |

## 查看评测证据

- [w-code-refactor 首轮对照](skills/w-code-refactor/evals/iteration-1/benchmark.md)记录了重构行为、报告规范和用时。
- [w-review 第三轮对照](skills/w-review/evals/iteration-3/benchmark.md)中，三个有效用例的断言通过数为 23/23，基线为 18/23。第四个用例的预期有误，已排除。各轮的样例和隔离条件不同，结果仅适用于对应实验。

## 参与维护

[维护入口](AGENTS.md) · [项目约定与验证命令](docs/project.md) · [新增或更新技能](docs/creating-skills.md) · [任务与复盘](tasks/todo.md)

仓库根目录采用 [MIT](LICENSE) 许可。[skill-creator](skills/skill-creator/LICENSE.txt) 与 [w-project-memory](skills/w-project-memory/LICENSE) 各自附带 Apache-2.0 许可。独立分发时请保留相应文件。
