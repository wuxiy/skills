# 技能库维护与验证

## 文档与技能登记一致性

- [x] 核对插件清单、各技能入口、独立许可、知识库索引和评测依据。
- [x] 按角色整理入口与维护说明，统一技能文档的版本字段。
- [x] 检查清单、技能元数据、目录索引、链接和分发包，记录验证边界。

## 验证与复盘

- [README](../README.md) 负责选型和安装，[项目约定](../docs/project.md)负责说明维护位置与验证方式。知识库导览覆盖 16 篇提示词、14 篇经验和 6 个工具条目。
- 插件清单严格校验通过，6 个登记目录、技能名称和 README 入口一致。随包校验器通过 6 份技能文档。w-review、w-code-refactor 与 w-create-readme 的版本移入 `metadata.version`，版本值、触发描述和正文未变。
- 项目记忆检查通过，重复预览保留四份入口文件。本地链接有效。w-project-memory 独立包与源仓库展开后的 8 个文件一致，单独复制后可只读预览。
- 未重跑历史评测、安装客户端插件或逐一验证外部链接。下次新增或改名时，按[贡献指南](../docs/creating-skills.md)同时核对目录、清单和选型表。

## 分批提交与推送

- [x] 核对 Matt Pocock 与其他开源技能能否由 Agent 分组写消息，脚本执行多次提交、一次推送。
- [x] 优先复用匹配实现，缺口明确时新增独立技能并登记。区分“分批提交并推送”和“只给拆分建议”。
- [x] 在临时仓库验证分组、授权边界、失败与重跑，检查清单和文档，记录结果。

### 选型与验证

- [Matt Pocock 的 implement](https://github.com/mattpocock/skills/blob/main/skills/engineering/implement/SKILL.md) 负责实现、提交与评审。[conventional-commit-batcher](https://github.com/cnkang/skills/blob/main/conventional-commit-batcher/SKILL.md) 提供分组流程和检查脚本。[hc](https://github.com/deligoez/hc) 可按计划拆分代码块并提交，仍需另行推送。[unbraid](https://github.com/aulianza/unbraid) 能统一推送，分组和消息需要调用模型。
- [w-batch-commit](../skills/w-batch-commit/SKILL.md) 复用当前 Agent 的上下文，按文件编号传入全部消息与分组，脚本只依赖 Python 标准库与 Git。已登记清单和 README。仅支持整文件和远端同名分支，失败保留已完成的批次。
- 独立复制后运行 `python3 -B w-batch-commit/evals/test_batch_commit.py -v`。[9 项集成测试](../skills/w-batch-commit/evals/test_batch_commit.py) 在 Python 3.9.6 和 3.14.3、Git 2.50.1 下均通过。临时裸仓库验证两次提交只推一次、远端回读、未选暂存项保留、旧计划拒绝、钩子失败、领先提交与分叉等情况。
- 插件清单严格校验、7 个技能入口和本地链接检查通过。隔离测试只使用本地裸远端，未量化 token 差异。实际发布时单独核对客户端触发和真实远端回读。

## 项目记忆技能 1.1.0

- [x] 核对[源仓库版本](https://github.com/wuxiy/agent-engineering-template/tree/25bcd8105243ccf39c97e7a1fdbb3902bb5b7a0a)、分发差异和现有技能入口。
- [x] 将 [w-project-memory](../skills/w-project-memory/SKILL.md) 同步为独立包，保留原有许可与本地分发方式。
- [x] 检查登记、独立初始化与交接断点，从现有分发入口复验并记录范围。

### 同步与验证

- 独立包的 8 个普通文件与源仓库展开结果逐字节一致。更新技能说明、脚本和三份模板，保留插件登记及许可。
- 插件清单严格校验及 7 个技能的元数据、目录和 README 入口核对通过。隔离副本完成预览、过期摘要拒绝、保留既有 README、重复运行和占位符检查。
- 从 Magpie 与 Codex 的现有链接运行 `walk`，正常路线通过，隐藏链接的反例返回 1，目标内容保持不变。验证范围为文件和脚本，未验证已开启会话的指令缓存。
