# 可维护性检查

只分析主 Agent 提供的脱敏采集结果。关注 `PROJECT SIGNALS`、`AI MAINTAINABILITY SUMMARY`／`DETAIL`、`VERIFICATION SURFACE`、`DECISION ARTIFACTS` 与 `DRIFT MARKERS`。

- 查找重要约束不可达、重复或冲突，核对相应任务是否能加载规则。
- 对实现、生成、发布或高风险操作，确认验证入口是否覆盖实际失败层。命令清单、空运行和仅打印通过的目标不算验证。
- 检查确有证据的失效引用、生成物漂移和重复修复。规则在忽略文件或私有覆盖中时，确认项目内的常规工作是否仍能遵守它。
- `context_status: UNKNOWN` 需要判断实际约束和风险。`NOT_APPLICABLE` 只说明当前扫描未发现对应需求。缺少某类文档、文件多或 TODO 多都需要结合具体影响。

返回有依据的问题、位置、影响、最小改进和证据缺口。没有可确认的问题时说明已检查的范围。不修改项目或请求额外的私有材料。
