# 事故台账与审阅回放

项目维护事故台账时，为已影响用户或分发构建的缺陷记录其表现和回归验证。沿用项目的路径、字段和顺序。以下是检查器支持的示例。

```markdown
## Incidents

<!-- layers: write-time, unit, integration, review, e2e, release, field -->

| ID | Reported | Symptom | Introduced | Fixed | Layer | Caught by |
|---|---|---|---|---|---|---|
| I-01 | 2026-01-02 | 用用户原话描述观察到的故障 | unknown | 1a2b3c4d | unit | `test_name_that_fails_on_the_old_code` |
```

`Symptom` 写可观察症状。`Introduced` 写引入提交，查不到时用 `unknown`。`Layer` 写最早应当检出的层级。`Caught by` 使用反引号指向实际测试名称或门禁文件路径。

需要时运行 `python3 "<skill-base-dir>/scripts/incident_ledger.py" --root "<project>"`。检查器核对编号、日期、提交、层级和测试或文件引用。浅克隆、未支持的声明和仅存在的测试均有证据边界。按项目实际入口证明测试能检出旧缺陷。

## 审阅回放

变更审阅提示或模型后，可用 `--plan` 取得各行的修复前版本和相关文件。把旧版本置于隔离工作树，给审阅者同样的材料，不提前告知预期答案。对照先前已知故障和有依据的正常改动，统计检出、误报和未决项。

已合并且未被后续修复的改动仍可能含缺陷。逐项复核新增发现。检出下降时先查输入、环境或规则变化，再决定是否采用新版。重复缺陷优先检查是否能在共同边界预防，回放记录按项目约定保存。
