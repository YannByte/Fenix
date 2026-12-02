# Fenix 仓库规则

Fenix 是 Yann 的开源 AI Agent Skill 库。保留用户已有修改，按任务读取相关文件。

## 按任务读取

- 开发与交付：[开发流程](docs/development.md)；开发脚本另读 [scripts/AGENTS.md](scripts/AGENTS.md)。
- 审阅：[fenix-review](.agents/skills/fenix-review/SKILL.md)。
- 验证：[fenix-verify](.agents/skills/fenix-verify/SKILL.md)。
- 提交与已授权推送：[fenix-commit](.agents/skills/fenix-commit/SKILL.md)。
- 本地安装：[fenix-install](.agents/skills/fenix-install/SKILL.md)。

## 内容组织

- 面向 Agent 的指令和命令行使用说明使用中文，包括技能触发条件、专项 Agent 定义、参考资料和模板。命令、字段名、约定值与依赖原文的示例按原格式书写。

- Skill 放在 `skills/<skill-name>/`，名称统一使用 `fenix-` 前缀，目录名使用小写英文和连字符。
- 项目专属工作流放在 `.agents/skills/`，沿用相同命名和元数据规则；不列入公开技能清单，不通过本地安装入口分发。
- 每个 Skill 必须有 `SKILL.md`，明确用途、触发条件、前置条件和执行步骤。
- `SKILL.md` 的 frontmatter 包含 `name` 和 `description`；名称与目录一致。
- 脚本放在 `scripts/`，参考资料放在 `references/`，模板与静态资源放在 `assets/`；按实际需要创建目录。
- 一项规则维护一处，其他位置使用相对链接引用。不要复制整段规则或虚构尚未实现的能力。

## 公开内容边界

- 只提交适合公开的通用内容，不提交账号、凭据、私有地址、个人数据或未经审查的运行输出。
- 引用或改编第三方内容时，注明来源并保留要求的许可证和署名。
- 不把本机绝对路径、私有工具或个人账户作为默认运行前提；需要配置时使用明确的示例。
- 新增 Skill 同步更新 `skills/README.md`；根 README 只维护项目说明和入口。

## 验证与交付

- 文档改动检查相对链接、目录和示例命令；不要将计划中的能力写成已有能力。
- 含脚本的 Skill 运行与改动相关的检查，并记录实际验证范围。
- 开发依赖和检查命令见 [README](README.md#本地验证)；新增 Skill、脚本或检查规则后运行 `make test`。维护检查器时补充能检出错误的回归样例。
- [VERSION](VERSION) 是仓库版本的唯一来源。模板放在 `assets/skill-template/`，不要在仓库根目录添加 `SKILL.md`，避免影响嵌套技能发现。
- 提交前检查差异和敏感信息，只暂存本次任务文件。
