# metrics.md - ChatBI Metric Definitions (Starter Draft)

> This file stores **business metric definitions**, not raw schema.
> Any metric in this file should be treated as a semantic contract candidate.
> Where the current DDL is insufficient to finalize the business definition, the metric must be marked as **待确认**.

## Usage Rules

- Prefer these definitions over field-name guessing.
- If a metric is marked **待确认**, the agent must either ask for clarification or look up a stronger semantic source.
- Metric definitions should specify source table, grain, filters, exclusions, and caveats.

---

## 1. 订单量

- **Metric name:** 订单量
- **English aliases:** order_count
- **Candidate source:** `rental_order`
- **Suggested SQL logic:** `COUNT(DISTINCT order_id)`
- **Default time field:** `create_time`
- **Common dimensions:** 门店、供应商、合作伙伴、订单状态、订单创建方式、订单履约类型
- **Caveats:**
  - 需确认是否过滤 `deleted=0` / `active=1`
  - 需确认是否按创建时间统计，还是按取车时间/完成时间统计

## 2. 已确认订单量

- **Metric name:** 已确认订单量
- **English aliases:** confirmed_order_count
- **Candidate source:** `rental_order`
- **Suggested SQL logic:** `COUNT(DISTINCT order_id) WHERE status >= 1`
- **Default time field:** 优先 `confirm_time`，若做创建口径漏斗则可能仍用 `create_time`
- **Caveats:**
  - 当前基于状态枚举推断，需业务确认“已确认”是否仅 `status = 1`，还是包含后续履约状态 `2/3/4`

## 3. 取消订单量

- **Metric name:** 取消订单量
- **English aliases:** canceled_order_count
- **Candidate source:** `rental_order`
- **Suggested SQL logic:** `COUNT(DISTINCT order_id) WHERE status = -1`
- **Default time field:** `reject_time` 或 `update_time`
- **Caveats:**
  - 需确认取消时间是否以 `reject_time` 为准
  - 需确认是否存在别的取消状态或软删除逻辑

## 4. 取消率

- **Metric name:** 取消率
- **English aliases:** cancel_rate
- **Candidate source:** `rental_order`
- **Suggested SQL logic:** `取消订单量 / 订单量`
- **Default time field:** 通常应统一为同一口径时间字段
- **Caveats:**
  - 分母需确认是全部订单量，还是某一状态前的有效订单量

## 5. 完成订单量

- **Metric name:** 完成订单量
- **English aliases:** completed_order_count
- **Candidate source:** `rental_order`
- **Suggested SQL logic:** `COUNT(DISTINCT order_id) WHERE status = 4`
- **Default time field:** 待确认（当前 DDL 中无明确完成时间字段）
- **Status:** 待确认
- **Caveats:**
  - 虽然状态有 `4=已完成`，但没有专门的完成时间字段，若按完成口径分析需额外确认时间取值规则

## 6. 急单量

- **Metric name:** 急单量
- **English aliases:** urgent_order_count
- **Candidate source:** `rental_order`
- **Suggested SQL logic:** `COUNT(DISTINCT order_id) WHERE urgent = 1`
- **Default time field:** `create_time`
- **Common dimensions:** 门店、供应商、状态、创建方式

## 7. 立即确认订单占比

- **Metric name:** 立即确认订单占比
- **English aliases:** instant_confirm_rate
- **Candidate source:** `rental_order`
- **Suggested SQL logic:** `COUNT(DISTINCT order_id WHERE instant_confirm = 1) / COUNT(DISTINCT order_id)`
- **Default time field:** `create_time`
- **Caveats:**
  - 需确认分母范围是否为全部订单，还是仅需确认类订单

## 8. 门店上线数

- **Metric name:** 门店上线数
- **English aliases:** active_store_count / online_store_count
- **Candidate source:** `rental_store`
- **Suggested SQL logic:** `COUNT(DISTINCT id) WHERE status = 1`
- **Default time field:** `create_time` 或快照时间
- **Caveats:**
  - 需确认是否还要过滤 `active=1 AND deleted=0`

## 9. 上架商品数

- **Metric name:** 上架商品数
- **English aliases:** listed_product_count
- **Candidate source:** `rental_product`
- **Suggested SQL logic:** `COUNT(DISTINCT id) WHERE status = 1`
- **Default time field:** `create_time` 或快照时间
- **Common dimensions:** 门店、供应商、合作伙伴、SIPP code
- **Caveats:**
  - 需确认商品统计口径按商品记录、SIPP 去重还是门店商品组合去重

## 10. GMV / 营收 / 收入

- **Metric name:** GMV / 营收 / 收入
- **Status:** 待确认
- **Candidate source:** `rental_order`
- **Possible fields:** `prepaid_amount`, `pay_on_arrival_amount`
- **Current interpretation:** 仅从 DDL 看，订单有预付金额和到付金额，但不能直接断言营收 = 两者简单相加。
- **Required clarification:**
  - 是否按订单创建时确认金额统计，还是按履约后实际结算统计
  - 是否需要区分币种 `currency` / `vendor_currency`
  - 是否需要做汇率换算（`rate_version`）
  - 是否包含取消单、No-show、退款或仅完成单

---

## Recommended Semantic Synonyms

- 订单量 = 订单数 = 单量
- 已确认订单 = 确认单量
- 取消订单 = 取消单量
- 门店上线数 = 在线门店数 = 已上线门店数
- 上架商品数 = 可售商品数
- 营收 = 收入 = revenue（待业务确认）
- GMV = 成交额（待业务确认）

---

## Next Enrichment Targets

To make this file production-ready, add:
- 明确的过滤条件（如 `deleted=0`, `active=1`）
- 时间口径约定（create / confirm / pickup / completion）
- 币种处理规则
- 城市/国家/供应商等公共维度口径
- funnel 类指标（确认率、取车率、完成率）
- 门店与商品供给相关派生指标

---

_This file is a starter semantic layer draft built from currently available DDL only._
