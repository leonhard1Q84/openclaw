# few_shots.md - Starter NL2SQL Examples

> These are starter examples for retrieval and pattern reuse.
> They are **reference patterns**, not blindly reusable SQL.
> Before execution, validate actual schema, metric definitions, and time semantics.

---

## Example 1: 每日订单量趋势

**用户问题**
过去 30 天每天的订单量是多少？

**意图识别**
- 指标：订单量
- 时间范围：过去 30 天
- 粒度：天
- 事实表：`rental_order`

**参考 SQL**
```sql
SELECT
  DATE(create_time) AS dt,
  COUNT(DISTINCT order_id) AS order_count
FROM rental_order
WHERE deleted = b'0'
  AND active = b'1'
  AND create_time >= CURRENT_DATE - INTERVAL 30 DAY
GROUP BY DATE(create_time)
ORDER BY dt;
```

**业务逻辑解析**
- 订单量按 `order_id` 去重统计。
- 默认按订单创建时间 `create_time` 出趋势。
- 示例中假设有效数据需过滤 `deleted=0` 且 `active=1`，正式环境需确认这是否为统一口径。

---

## Example 2: 各门店已确认订单量排行

**用户问题**
本月各门店已确认订单量 Top 10 是什么？

**意图识别**
- 指标：已确认订单量
- 维度：门店
- 时间范围：本月
- 涉及表：`rental_order`, `rental_store`

**参考 SQL**
```sql
SELECT
  s.id AS store_id,
  s.name AS store_name,
  COUNT(DISTINCT o.order_id) AS confirmed_order_count
FROM rental_order o
JOIN rental_store s
  ON o.store_id = s.id
WHERE o.deleted = b'0'
  AND o.active = b'1'
  AND o.status >= 1
  AND o.create_time >= DATE_FORMAT(CURRENT_DATE, '%Y-%m-01')
GROUP BY s.id, s.name
ORDER BY confirmed_order_count DESC
LIMIT 10;
```

**业务逻辑解析**
- 示例将“已确认订单”理解为状态已进入确认及后续履约阶段。
- 若业务只认 `status = 1` 为“已确认”，则 SQL 需调整。
- 门店默认按 `store_id` 归属，而不是取车/还车门店。

---

## Example 3: 取消率按门店分组

**用户问题**
上周各门店的取消率是多少？

**意图识别**
- 指标：取消率
- 维度：门店
- 时间范围：上周
- 涉及表：`rental_order`, `rental_store`

**参考 SQL**
```sql
SELECT
  s.id AS store_id,
  s.name AS store_name,
  COUNT(DISTINCT CASE WHEN o.status = -1 THEN o.order_id END) * 1.0
    / NULLIF(COUNT(DISTINCT o.order_id), 0) AS cancel_rate
FROM rental_order o
JOIN rental_store s
  ON o.store_id = s.id
WHERE o.deleted = b'0'
  AND o.active = b'1'
  AND o.create_time >= CURRENT_DATE - INTERVAL 7 DAY
  AND o.create_time < CURRENT_DATE
GROUP BY s.id, s.name
ORDER BY cancel_rate DESC;
```

**业务逻辑解析**
- 分子为取消订单量，分母为总订单量。
- 当前使用创建时间口径；若业务要求按取消发生时间统计，需改用 `reject_time`。

---

## Example 4: 已上线门店数

**用户问题**
当前已上线门店有多少？

**意图识别**
- 指标：门店上线数
- 事实/维表：`rental_store`

**参考 SQL**
```sql
SELECT COUNT(DISTINCT id) AS online_store_count
FROM rental_store
WHERE status = 1
  AND deleted = b'0'
  AND active = b'1';
```

**业务逻辑解析**
- 根据当前 DDL，`status = 1` 表示已上线。
- 是否还要叠加 `active=1`、`deleted=0` 需与统一口径保持一致。

---

## Example 5: 各门店上架商品数

**用户问题**
每个门店当前上架了多少商品？

**意图识别**
- 指标：上架商品数
- 维度：门店
- 涉及表：`rental_product`, `rental_store`

**参考 SQL**
```sql
SELECT
  s.id AS store_id,
  s.name AS store_name,
  COUNT(DISTINCT p.id) AS listed_product_count
FROM rental_product p
JOIN rental_store s
  ON p.store_id = s.id
WHERE p.status = 1
  AND p.deleted = b'0'
  AND p.active = b'1'
GROUP BY s.id, s.name
ORDER BY listed_product_count DESC;
```

**业务逻辑解析**
- 当前按商品记录数统计上架商品。
- 若业务按 SIPP 去重或按商品配置组合统计，SQL 需调整。

---

## Example 6: 急单占比趋势

**用户问题**
最近两周每天急单占比变化如何？

**意图识别**
- 指标：急单占比
- 时间范围：最近两周
- 粒度：天
- 事实表：`rental_order`

**参考 SQL**
```sql
SELECT
  DATE(create_time) AS dt,
  COUNT(DISTINCT CASE WHEN urgent = b'1' THEN order_id END) * 1.0
    / NULLIF(COUNT(DISTINCT order_id), 0) AS urgent_rate
FROM rental_order
WHERE deleted = b'0'
  AND active = b'1'
  AND create_time >= CURRENT_DATE - INTERVAL 14 DAY
GROUP BY DATE(create_time)
ORDER BY dt;
```

**业务逻辑解析**
- 当前将 `urgent` 视为布尔位字段。
- 若数据库执行层对 bit 字段比较方式有差异，需根据实际引擎调整写法。

---

## Reuse Guidance

When retrieving examples:
- 优先匹配相同指标
- 其次匹配相同维度或时间粒度
- 最后匹配相似 join 路径

Always re-check:
- metric definition
- active/deleted filters
- time field choice
- enum interpretation
- store join semantics (`store_id` vs `pickup_location_id` vs `dropoff_location_id`)

---
