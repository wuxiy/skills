# AI 时代实用代码仓库收录

这里按用途整理第三方项目，便于比较适用场景和使用限制。版本、许可与安装方式请以各自上游为准。插件与本仓库自有技能见[技能目录](../README.md#按任务选择技能)。

## 收录列表

| 仓库 | 定位 | 说明 |
|------|------|------|
| [VoltAgent/awesome-design-md](repos/awesome-design-md.md) | Agent UI 设计对齐 | 主流品牌设计系统的 DESIGN.md 合集，丢进项目后让 Coding Agent 生成匹配的界面。 |
| [tt-a1i/archify](repos/archify.md) | 交互式架构图 Skill | 代码库/系统描述 → 精美交互式系统图（架构/工作流/时序/数据流/生命周期），Node.js 渲染+校验。 |
| [iOfficeAI/OfficeCLI](repos/officecli.md) | Office 文档自动化 CLI | 专为 AI Agent 打造：一行命令读写/编辑/自动化 Word/Excel/PPT，单一二进制免装 Office。 |
| [Tencent/teamai-cli](repos/teamai-cli.md) | 团队 Agent 资源编排 | git 仓作单一事实源，统一分发 skills/rules/hooks/MCP/知识到 Claude Code/Codex/Cursor 等所有 Agent。 |
| [evoiz/Agentic-Design-Patterns](repos/agentic-design-patterns.md) | Agent 设计模式教材 | 《Agentic Design Patterns》配套仓：21 章 PDF + Jupyter notebook，系统讲 Agent 模式语言（提示链/路由/记忆/MCP/A2A/护栏/评估等）。 |
| [nektos/act](repos/act.md) | 本地跑 GitHub Actions | Docker 容器在本地执行验证 workflow，免 commit/push 等 CI；可当本地任务执行器替代 Makefile。 |

---

## 收录标准

收录至少满足一项的项目。

- 在编码工作流中能减少重复操作或返工。
- 能处理上下文污染、文档漂移、界面一致性等具体问题。
- 有可核对的社区实践或实际项目使用记录。

## 新增条目

复制[收录模板](_template.md)到 `repos/<仓库名>.md`，附上来源、适用条件、安装或使用方式、已知限制。区分上游说明和实际验证，更新上表中的相对链接。提示词和工程经验见[场景导览](../vibe-code/README.md)。
