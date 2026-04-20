# ChatBI skill chain

这组 skills 对应一条渐进式问数链路，而不是“直接写 SQL 然后执行”。

## Recommended order

1. `resolve-context`
   - 将自然语言问题解析成结构化分析意图。
2. `few-shot-retrieval`
   - 检索相似成功案例，补充 join / 分组 / 时间口径模式。
3. `schema-fetcher`
   - 按需拉取相关表/视图的最小必要元数据。
4. `draft-sql`
   - 基于语义定义、元数据和 few-shot 生成候选 SQL。
5. `validate-sql`
   - 在执行前做正确性、安全性、边界校验。
6. `execute-sql`
   - 以 dry_run / explain / execute 模式运行 SQL，并返回结构化结果或错误。

## Repair loop

如果 `execute-sql` 返回可修复错误，应优先进入：

- `schema-fetcher`
- `draft-sql`
- `validate-sql`
- `execute-sql`

而不是盲目重试。

## Design principles

- 先语义，后 SQL。
- 先最小上下文，再按需扩展。
- 不把全库 schema 一次性塞进上下文。
- 不在 skill 输出中暴露凭据或连接细节。
- 所有 SQL 都应经过校验，再决定是否执行。

## Directory convention

每个 skill 目录建议至少包含：

- `SKILL.md`：能力说明、输入输出契约、边界、示例
- `examples/input.json`：输入样例
- `examples/output.json`：输出样例
- `*.py`：脚本入口或占位实现

## Current status

当前仓库已具备：

- 六个核心 skill 的 `SKILL.md`
- 每个 skill 的 `examples/input.json`
- 每个 skill 的 `examples/output.json`
- 每个 skill 的 Python 占位脚本

下一步最值得做的是把占位脚本升级成真正可串联的实现，优先顺序建议为：

1. `resolve-context`
2. `schema-fetcher`
3. `validate-sql`
4. `draft-sql`
5. `execute-sql`
6. `few-shot-retrieval`
