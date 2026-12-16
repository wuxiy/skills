# 技能库维护约定

`w-skills` 把可安装的技能与供人阅读的工程资料分开。修改时先判断交付对象，再定位该更新的文件。

## 维护位置

| 内容 | 权威位置 | 更新规则 |
| --- | --- | --- |
| 插件名称、版本、加载路径 | [marketplace.json](../.claude-plugin/marketplace.json) | 核对所有登记目录和入口。其他文档只链接清单，避免复制版本号 |
| 单个技能的行为和适用范围 | [skills/](../skills/) 中各自的 SKILL.md | 同目录包含运行时需要的资源。新增、改名和行为变化按[贡献指南](creating-skills.md)处理 |
| 面向使用者的选型和安装 | [README](../README.md) | 说明在什么场景选择哪个技能，链接到实际入口 |
| 提示词与实战经验 | [vibe-code](../vibe-code/README.md) | 文章按主题归档，维护场景导览和同级链接 |
| 第三方项目介绍 | [ai-repos](../ai-repos/README.md) | 按[条目模板](../ai-repos/_template.md)记录用途、来源、适用条件和限制 |
| 验证结果 | 技能目录中的 evals 及[任务复盘](../tasks/todo.md) | 保留原始样例、排除理由、版本和结果。新实验另开轮次 |

知识库文章可在仓库内互相引用。安装后的技能只能依赖自身包内文件和明确说明的运行环境。只在插件清单中登记可安装技能。

## 独立分发与来源

- 自有技能使用 `w-` 前缀。保留引入的 [skill-creator](../skills/skill-creator/SKILL.md) 原名，更新时核对[来源](https://github.com/anthropics/skills)及随包许可。
- [w-project-memory](../skills/w-project-memory/SKILL.md) 来自 [agent-engineering-template](https://github.com/wuxiy/agent-engineering-template)。行为、脚本和起始模板在源仓库维护。按源仓库的分发说明展开脚本、模板和许可，再核对差异。技能库中的副本必须能单独复制运行。
- 评测产物、知识库和其他技能的相对路径不能充当安装后的运行依赖。根目录 [AGENTS.md](../AGENTS.md) 与 [CLAUDE.md](../CLAUDE.md) 只负责维护指引。

## 验证命令

在仓库根目录运行。插件检查需要 Claude Code CLI。技能校验建议使用 Python 3.10+，当前 Python 环境需能导入 PyYAML。各技能自身的运行要求见各自的说明。

```sh
claude plugin validate .claude-plugin/marketplace.json --strict
python3 -c 'import yaml'
(
  for skill in skills/*/SKILL.md; do
    python3 -B skills/skill-creator/scripts/quick_validate.py "$(dirname "$skill")" || exit 1
  done
)
```

再核对实际登记集合、目录名和说明页链接。以下命令按单插件布局检查，缺失、重复或未登记的技能都会使检查失败。

```sh
python3 -B - <<'PY'
from pathlib import Path
import json
import yaml

manifest = json.loads(Path(".claude-plugin/marketplace.json").read_text())
plugin, = manifest["plugins"]
registered = [Path(p) for p in plugin["skills"]]
folders = {p.parent for p in Path("skills").glob("*/SKILL.md")}
assert len(registered) == len(set(registered)), "重复登记"
assert folders == set(registered), folders.symmetric_difference(registered)
readme = Path("README.md").read_text()
for folder in registered:
    entry = folder / "SKILL.md"
    metadata = yaml.safe_load(entry.read_text().split("---", 2)[1])
    assert metadata["name"] == folder.name, entry
    assert f"]({entry})" in readme, entry
print(f"已核对 {len(registered)} 个技能入口")
PY
```

格式和登记通过后，将改动的技能复制到干净目录，按[独立验证流程](creating-skills.md#独立验证)检查预期行为和授权边界。只改知识库时，验证改动页面的链接与索引覆盖情况。

## 评测与交接

- [w-code-refactor 的样例生成脚本](../skills/w-code-refactor/evals/setup-fixtures.sh)会重建自己的 fixtures 目录。需要复现时，在隔离副本运行 `bash skills/w-code-refactor/evals/setup-fixtures.sh`，保留原工作区。
- [w-review 的用例](../skills/w-review/evals/evals.json)和各轮报告记录评审行为。比较结果时核对断言口径、基线隔离和作废用例，参见[第三轮报告](../skills/w-review/evals/iteration-3/benchmark.md)。
- 交接时写清改动技能、实际被测版本、已验证路径与未覆盖条件。格式校验、独立运行、客户端触发和远程发布分别记录。
