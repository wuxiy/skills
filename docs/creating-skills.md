# 新增与更新技能

适用于本仓库的自有技能。组织方式参考 [baoyu-skills](https://github.com/JimLiu/baoyu-skills)。维护外部引入的包时，先查[分发来源](project.md#独立分发与来源)，保留原名与随包许可。

## 1. 确定职责

先写出一个应触发的请求和一个容易混淆的请求。区分只读评审、实际修改和对外发布。例如，“看看这个方案有什么风险”需要评审，“按意见重构并验证”才涉及修改。已有技能可以承担同一目标时，优先完善原入口。

## 2. 编写入口

在 `skills/w-<名称>/` 创建 `SKILL.md`。自有技能使用 `w-` 前缀，名称与目录一致，最多 64 个字符，使用小写字母、数字和连字符。避免保留名称和连续连字符。

```yaml
---
name: w-example
description: >-
  核对项目验收清单中的证据。适用于“检查验收依据”或“review acceptance evidence”，
  输出缺少验证的条目与建议复现步骤，保持只读。
metadata:
  version: "1.0.0"
---
```

- 描述用第三人称写清用途、触发场景和边界，最长 1024 个字符。需要标识版本时，用 `metadata.version` 字符串。可用字段以[仓库校验器](../skills/skill-creator/scripts/quick_validate.py)为准。
- 正文写操作顺序、分支条件和完成判据，尽量控制在 500 行以内。需要时再加载 `references/` 下的详细资料。入口直接链接对应文件，避免层层跳转。
- 重复执行、需要稳定结果的操作放入 `scripts/`。说明运行环境、输入、输出、可能的写入和失败后的处理。模板放在包内，脚本按自身位置定位资源。
- 独立复制一个技能目录后，所有内部引用都要可用。运行时所需的规则写在包内，避免依赖仓库根目录、其他技能或个人绝对路径。

## 3. 登记和说明

1. 在[插件清单](../.claude-plugin/marketplace.json)的 `plugins[0].skills` 中登记 `./skills/w-<名称>`，每个路径只出现一次。
2. 在 [README 的选型表](../README.md#按任务选择技能)补充场景、入口链接与预期产出。改名时搜索旧入口，区分当前说明和历史评测材料。
3. 只有维护边界、来源或验证方式变化时才调整[项目约定](project.md)。[AGENTS.md](../AGENTS.md) 与 [CLAUDE.md](../CLAUDE.md) 共用指引，无需重复维护技能列表。

## 独立验证

先执行[清单和元数据检查](project.md#验证命令)。再将目标技能整目录复制到临时位置，脱离仓库源码检查相对路径。脚本型技能至少验证正常操作、失败或冲突、重复执行。只读型技能要核对操作前后目标工作区是否保持原样。

例如，下列命令在隔离目录验证项目记忆技能的预览。成功时输出创建计划，目标目录仍为空。

```sh
stage=$(mktemp -d)
cp -R skills/w-project-memory "$stage/"
mkdir "$stage/example"
python3 -B "$stage/w-project-memory/scripts/project_memory.py" init "$stage/example"
test -z "$(ls -A "$stage/example")"
```

有行为变化时，可用 [skill-creator](../skills/skill-creator/SKILL.md) 组织评测。在 `evals/` 中保存用例、判据和分轮结果。使用相同输入与权限，对照组和技能组分别启动独立环境。标记作废样例并解释原因。生成的嵌套 Git 工程和大体积工作副本按 [忽略规则](../.gitignore)处理，保留必要的再生说明。
