# metadata.md - ChatBI Physical Metadata Summary

> Database: `ixtech_rental`
>
> This file is a **compact routing-oriented metadata summary** for ChatBI retrieval.
> It is **not** a full DDL dump. The purpose is to help the agent decide **which tables matter** and **when detailed schema should be fetched dynamically**.

## Usage Rules

- Start from this file when the user asks a data question.
- Use it to identify the likely business domain, candidate tables, join path, and time fields.
- If the question requires exact field validation, enum interpretation, or missing columns, call `get_table_info()` for the relevant table(s).
- Never inject full DDL for unrelated tables.

---

## Core Table Index

| 业务域 | 表名 | 一句话说明 | 常见问数场景 | 核心时间字段 | 主关联键 |
|------|------|----------|-------------|-------------|---------|
| 租车订单 | `rental_order` | 租车订单主表，承载订单状态、门店、预约、金额与履约信息 | 订单量、GMV/营收候选、确认率、取消率、取还车转化、急单分析、门店订单分析 | `create_time`, `update_time`, `pickup_time`, `dropoff_time`, `confirm_time`, `reject_time` | `order_id`, `store_id`, `vendor_id`, `partner_id`, `pickup_location_id`, `dropoff_location_id` |
| 商品供给 | `rental_product` | 租车商品表，按门店/供应商维护商品与上架状态 | 上架商品数、供给覆盖、按门店/供应商统计商品状态 | `create_time`, `update_time` | `store_id`, `vendor_id`, `partner_id` |
| 门店 | `rental_store` | 门店主数据表，包含门店名称、城市、国家、地址、站点类型和状态 | 门店维度分析、城市分布、机场店分析、门店状态分析、订单按门店归因 | `create_time`, `update_time` | `id`, `vendor_id`, `partner_id`, `city_id`, `country_id` |

---

## Table Summaries

### 1. `rental_order`

**Business role**
- 租车订单事实主表。
- 适合作为订单量、履约进度、确认/取消/完成情况分析的核心事实来源。
- 涉及金额字段，但“营收/GMV”的最终业务口径仍需在 `metrics.md` 中定义，不应仅凭字段名直接下结论。

**Important fields**
- 订单标识：`order_id`, `order_code`
- 门店关联：`store_id`, `pickup_location_id`, `dropoff_location_id`
- 组织关联：`vendor_id`, `partner_id`, `vendor_brand_id`
- 金额相关：`prepaid_amount`, `pay_on_arrival_amount`, `currency`, `vendor_currency`
- 履约时间：`pickup_time`, `dropoff_time`, `confirm_time`, `reject_time`, `noshow_time`
- 状态字段：`status`, `order_type`, `create_type`, `urgent`, `instant_confirm`

**Known enum / business hints**
- `status`: `-1=已取消`, `0=待确认`, `1=已确认`, `2=已取车`, `3=已还车`, `4=已完成`
- `order_type`: `1=普通订单`, `2=online checkin`, `3=自主取还`
- `create_type`: `1=到店订单`, `2=api创建`, `3=手动导入`, `4=线下外部渠道订单`
- `urgent`: `0=否`, `1=是`
- `instant_confirm`: `1=立即确认`, `0=二次确认`

**Common analysis routes**
- 订单量趋势：通常基于 `create_time`
- 履约分析：通常结合 `status`, `pickup_time`, `dropoff_time`
- 确认时效：通常结合 `create_time`, `confirm_time`, `confirm_duration`
- 取消分析：通常结合 `status=-1`, `reject_time`
- 门店订单分析：通常关联 `rental_store`

**Join hints**
- `rental_order.store_id = rental_store.id`
- 如问题明确区分取车/还车门店，也可能需要：
  - `rental_order.pickup_location_id = rental_store.id`
  - `rental_order.dropoff_location_id = rental_store.id`

**When to fetch detailed schema**
- 用户问到特定状态口径、金额口径、门店归属逻辑或自助取还细分场景时
- SQL 报字段不存在、枚举不清或 join 逻辑不确定时

---

### 2. `rental_product`

**Business role**
- 商品供给表，更偏商品配置/上架状态而不是订单成交事实。
- 适合回答“有哪些商品在卖”“各门店/供应商上架商品数”“供给覆盖度”等问题。

**Important fields**
- 组织与门店关联：`store_id`, `vendor_id`, `partner_id`
- 商品识别：`sipp_code`
- 配置字段：`insurance_ids`, `special_equip_config_ids`
- 状态字段：`status`

**Known enum / business hints**
- `status`: `0=下架`, `1=上架`

**Common analysis routes**
- 门店上架商品数
- 供应商供给覆盖情况
- 某类 SIPP 车型供给分布

**Join hints**
- `rental_product.store_id = rental_store.id`

**When to fetch detailed schema**
- 用户问到保险、附加设备、SIPP 维度拆解时
- 需要验证 JSON 字段结构时

---

### 3. `rental_store`

**Business role**
- 门店维度主表。
- 适合作为城市、国家、站点类型、机场属性、门店状态等分析的维表来源。

**Important fields**
- 门店标识：`id`, `code`, `name`, `name_eng`
- 地理维度：`country_id`, `province_id`, `city_id`, `address`, `location_address`, `longitude`, `latitude`
- 门店分类：`store_type`, `site_type`, `location_type`, `connection_method`
- 门店状态：`status`
- 机场属性：`iata`

**Known enum / business hints**
- `store_type`: `0=门店`, `1=服务点`
- `site_type`: `1=机场店`, `2=市中心点`, `3=火车站店`
- `status`: `0=待上线`, `1=已上线`, `2=禁用`
- `location_type`: 区分机场内/外门店

**Common analysis routes**
- 城市/国家维度的门店分布
- 机场店 vs 市中心店对比
- 门店上线状态统计
- 订单按门店、城市、国家聚合时的维度补充

**Join hints**
- 常见被 `rental_order` 与 `rental_product` 通过 `store_id` 关联

**When to fetch detailed schema**
- 用户问到接驳方式、机场位置、取还车指引等细粒度门店属性时

---

## Current Known Join Paths

```text
rental_order.store_id -> rental_store.id
rental_order.pickup_location_id -> rental_store.id
rental_order.dropoff_location_id -> rental_store.id
rental_product.store_id -> rental_store.id
```

## Known Caveats

1. `rental_order` 中有金额字段，但“营收/GMV/收入”不能直接等同于某一个字段，必须依赖业务口径定义。
2. `store_id`、`pickup_location_id`、`dropoff_location_id` 都可能和门店有关，问数时必须确认用户要的是下单门店、取车门店还是还车门店。
3. 订单状态、门店状态、商品状态都带业务枚举，不能仅按数字直译，建议优先查语义层或枚举映射。
4. 目前这里只覆盖了最核心的 3 张表，后续应继续扩充供应商、城市/国家字典、支付、库存等相关表摘要。

---

_This file is a starter metadata template built from the currently provided core DDL._
