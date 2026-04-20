# [System] 超卖（Overbooking）订单 AI 日报自动化方案

> **模块**: System Ops / Overbooking Monitoring
> **版本**: v1.2
> **最后更新**: 2026-03-24
> **作者**: Codex (AI Assistant)

---

## 更新日志

- **v1.2 (2026-03-24)**: 补回函数计算 / Serverless 备选方案，增加两种部署路线对比、Serverless 拓扑与适用条件。
- **v1.1 (2026-03-24)**: 统一“超卖/overbooking”术语，明确 `tenant_id = vendor_id` 口径，区分“加盟商”与“OTA 渠道”，补充阿里云环境下的 LLM 调用链路、Excel 下载链路与飞书应用接入方案。
- **v1.0 (2026-03-24)**: 初始化区超售通知自动化方案，覆盖 SQL 抽取、Excel 生成、LLM 总结、飞书推送、调度、异常处理与实施计划。

---

## 1. 背景与目标

### 1.1 业务背景

当前 overbooking 超卖订单监控依赖人工流程：

1. 每天早上 `09:00` 手工执行 SQL。
2. 导出超卖订单的汇总与明细 Excel。
3. 将结果发送到飞书群，并通知相关人员跟进。

这一流程的主要问题：

- 依赖人工执行，存在漏发、延迟、忘记跟进的风险。
- 数据整理、导出、发送步骤重复，效率低。
- “距离取车时间 24 小时内”的高风险订单未被稳定高亮。
- 当前只有原始明细，没有便于管理者快速阅读的 AI 摘要。

### 1.2 目标

| # | 目标 | 说明 |
|---|---|---|
| 1 | 自动跑数 | 每天 `09:00` 自动查询 overbooking 订单，无需人工执行 SQL。 |
| 2 | 自动生成报表 | 自动输出汇总和明细 Excel。 |
| 3 | 自动推送飞书 | 自动发送日报到飞书群。 |
| 4 | 自动风险分级 | 自动识别 `P0/P1/P2`，尤其高亮 `24 小时内取车` 订单。 |
| 5 | LLM 自动摘要 | 对当天 overbooking 数据生成简短总结和处理建议。 |
| 6 | 可回溯可补跑 | 支持日志、失败重试、补跑、幂等。 |

### 1.3 非目标

- 本期不做自动排车或自动修复 overbooking。
- 本期不建设 BI 仪表盘，仅交付日报自动化闭环。
- 本期不让 LLM 参与事实计算，数值口径始终以 SQL 结果为准。

---

## 2. 核心术语与数据口径

### 2.1 名词统一

| 术语 | 英文 | 本文定义 |
|---|---|---|
| 超卖 | Overbooking | 订单处于待排/未完成履约分配的风险状态，本文统一用 `overbooking` 指代。 |
| 租户 | Tenant | 业务租户主体，对应系统中的 `tenant_id`。 |
| `vendor_id` | Vendor ID | 数据库存储字段；**在本系统中与 `tenant_id` 等值**，无需再引入第二套业务概念。 |
| 加盟商 | Franchisee | 业务加盟商主体，来源于 `platform_partner` 等关联数据；**不是 OTA 渠道**。 |
| OTA 渠道 | OTA Channel | 订单来源渠道，如 `Booking.com`、`Trip.com`；通常来自 `platform_order.source_channel`。 |

### 2.2 本文约束

- 文档中的业务口径统一使用 `tenant_id`，不再单独引入 `vendor_id` 概念。
- 若 SQL 里出现 `rental_vehicle_range.vendor_id`，仅表示存储实现字段，业务含义等于 `tenant_id`。
- `加盟商` 与 `OTA 渠道` 必须拆开统计、拆开展示，禁止混淆。
- 时间字段建议统一按 **UTC 存储、Asia/Shanghai 展示** 的方式处理。

---

## 3. 推荐总体方案

### 3.1 首选技术组合

推荐采用：

`阿里云 ECS + 阿里云 RDS(MySQL) + Python 定时脚本 + 阿里云 OSS + 可插拔 LLM（阿里云百炼 / OpenAI-Compatible 中转站） + 飞书应用`

原因：

- ECS 与 RDS 可走 VPC 内网，数据库访问更安全。
- Python 适合报表、Excel、HTTP API、定时任务场景。
- OSS 适合承载可下载 Excel 文件。
- 阿里云百炼/DashScope 适合在阿里云环境中直接调用 LLM。
- 若公司已有外部模型网关或 OpenAI-Compatible 中转站，也可以无缝切换。
- 飞书应用模式比单纯 webhook 更适合后续文件发送、卡片消息、@提醒扩展。

### 3.2 备选技术组合：函数计算 / Serverless

备选可采用：

`阿里云函数计算 FC + 定时触发器 + RDS(MySQL) + 阿里云 OSS + 可插拔 LLM（百炼 / OpenAI-Compatible 中转站） + 飞书应用`

适用场景：

- 团队不想长期维护 ECS 上的运行环境。
- 任务频率低，例如每天只跑 `1-2` 次。
- 希望按量付费，减少闲置计算资源。
- 愿意接受函数计算在私网访问、依赖打包、调试排障上的额外复杂度。

主要特点：

- 定时触发天然适合日报型任务。
- 无需常驻进程，运维负担更轻。
- 代码仍然可以保留 Python 实现，业务逻辑与 ECS 方案大体复用。
- 如果函数需要访问 VPC 内的 RDS，需配置 VPC/交换机/安全组，落地时不能忽略网络连通。

### 3.3 两种部署路线对比

| 方案 | 组成 | 优点 | 缺点 | 结论 |
|---|---|---|---|---|
| `ecs_cron` | ECS + cron + Python | 最直观、最好排查、最适合访问私网 RDS 和本地落地文件 | 需要维护主机、日志和运行环境 | **首选** |
| `fc_timer` | 函数计算 + 定时触发器 + Python | 无常驻主机、按量付费、调度简单 | VPC、依赖、冷启动、调试和文件落地更绕一些 | **备选** |

> 当前文档仍以 `ecs_cron` 作为首选，不是因为 Serverless 不可行，而是因为这个报表任务同时涉及私网 DB、Excel 生成、OSS 上传、飞书发送和可能的外部模型调用，ECS 路线更稳、更容易第一次落地成功。

### 3.4 方案分层

| 层 | 组件 | 职责 |
|---|---|---|
| 调度层 | cron / systemd timer / FC Timer Trigger | 每天 `09:00` 触发任务 |
| 数据层 | RDS MySQL | 查询 overbooking 汇总和明细 |
| 计算层 | Python Runner / FC Handler | 风险分级、聚合、脱敏、生成 Excel |
| AI 层 | DashScope / 百炼 / OpenAI-Compatible Relay | 基于聚合 JSON 生成日报总结 |
| 文件层 | OSS 私有 Bucket | 存储 Excel 并生成签名下载链接 |
| 通知层 | Feishu App | 发送日报卡片、文本、文件或下载链接 |

### 3.5 阿里云部署拓扑：ECS 首选

```mermaid
flowchart LR
    A[cron 09:00 on ECS] --> B[Python Report Runner]
    B --> C[RDS MySQL over VPC]
    B --> D[DashScope / OpenAI-Compatible Relay]
    B --> E[OSS Private Bucket]
    B --> F[Feishu Open Platform API]
    E --> G[Signed Download URL]
    D --> H[AI Summary]
    G --> I[Feishu Card Message]
    H --> I
```

### 3.6 阿里云部署拓扑：Serverless 备选

```mermaid
flowchart LR
    A[FC Timer Trigger 09:00] --> B[Function Compute Python Handler]
    B --> C[RDS MySQL over VPC]
    B --> D[DashScope / OpenAI-Compatible Relay]
    B --> E[OSS Private Bucket]
    B --> F[Feishu Open Platform API]
    E --> G[Signed Download URL]
    D --> H[AI Summary]
    G --> I[Feishu Card Message]
    H --> I
```

### 3.7 Serverless 方案落地要点

- 函数计算若访问私网 RDS，需要绑定正确的 `VPC + vSwitch + Security Group`。
- Excel 文件建议先生成到函数临时目录，再立即上传 OSS，不依赖本地持久存储。
- 若使用外部模型中转站或飞书开放平台，函数仍需具备稳定公网出口能力。
- 若日报脚本依赖较多 Python 三方库，建议提前打好部署包或使用自定义运行时镜像。
- 若单次执行时间可能偏长，需提前校验函数执行时长限制与超时配置。

### 3.8 阿里云网络建议

- ECS 与 RDS 放在同一 VPC，通过内网访问数据库。
- ECS 或函数计算若需要调用 DashScope、外部模型中转站、飞书开放平台、OSS 公网域名，需具备稳定出公网能力：
  - 方案 A：ECS 绑定 EIP。
  - 方案 B：私网 ECS 走 NAT Gateway 出公网。
  - 方案 C：函数计算所在网络通过 NAT 或平台支持的公网出口访问外部 API。
- 若安全要求更高，可将外呼统一经过公司出口代理。
- 生产环境建议：
  - RDS 只对白名单/VPC 开放。
  - OSS Bucket 设为私有。
  - 飞书与 LLM 密钥通过环境变量或 Secret Manager 注入。

---

## 4. 端到端流程

### 4.1 每日执行主流程

1. `09:00` 定时触发任务。
2. 使用只读数据库账号连接 RDS。
3. 查询 overbooking 明细。
4. 在应用层完成：
   - `加盟商` 维度统计
   - `OTA 渠道` 维度统计
   - `P0/P1/P2` 风险分级
   - 脱敏
   - 排序
5. 生成本地 Excel 文件。
6. 上传 Excel 到 OSS 私有 Bucket。
7. 生成带时效的下载链接。
8. 将聚合结果发给配置好的 LLM 提供方，生成中文摘要。
9. 通过飞书应用发送日报卡片或文本消息。
10. 写入运行日志和发送结果。

### 4.2 补跑与重发

建议脚本支持：

- `--date 2026-03-24`：指定日期补跑
- `--dry-run`：只查数、不发飞书
- `--skip-llm`：跳过 LLM，直接走模板摘要
- `--replay-run-id xxx`：重发历史某次结果

---

## 5. 风险分级与业务规则

### 5.1 风险等级

| 等级 | 条件 | 含义 | 处理建议 |
|---|---|---|---|
| `P0` | `pickup_time <= 当前时间` | 已到或已过取车时间仍未完成分配 | 飞书置顶提醒，需立即人工介入 |
| `P1` | `0 < pickup_time - 当前时间 <= 24h` | 24 小时内即将取车 | 重点高亮，优先处理 |
| `P2` | `pickup_time - 当前时间 > 24h` | 普通待排 | 正常展示 |

### 5.2 明细推荐字段

| 字段 | 说明 |
|---|---|
| `franchisee_name` | 加盟商名称 |
| `ota_channel` | OTA 渠道，如 `Booking.com`、`Trip.com` |
| `source_order_code` | 平台订单号 |
| `order_code` | 内部订单号 |
| `model_name_en` | 车型 |
| `order_time_local` | 下单时间 |
| `pickup_time_local` | 取车时间 |
| `dropoff_time_local` | 还车时间 |
| `hours_to_pickup` | 距取车小时数 |
| `risk_level` | `P0/P1/P2` |

### 5.3 排序规则

明细默认按以下顺序输出：

1. `risk_level`: `P0 -> P1 -> P2`
2. `pickup_time_local` 升序
3. `order_time_local` 降序

---

## 6. SQL 设计

### 6.1 设计原则

- 数据过滤统一用 `tenant_id` 业务口径。
- SQL 落库字段仍然使用 `rvr.vendor_id = :tenant_id`。
- 不在 SQL 中混写“加盟商”和“OTA 渠道”概念。
- 时区转换尽量放到应用层，避免数据库会话时区造成偏差。

### 6.2 推荐明细 SQL

> 当前日报更建议以“明细 SQL + 应用层聚合”为主，这样可以同时产出“加盟商分布”和“OTA 渠道分布”。

```sql
SELECT
  pp.`name` AS franchisee_name,
  po.`source_order_code` AS source_order_code,
  po.`source_channel` AS ota_channel,
  po.`order_time` AS order_time_utc,
  poc.`last_name` AS customer_last_name,
  poc.`first_name` AS customer_first_name,
  poc.`email` AS customer_email,
  ro.`order_code` AS order_code,
  vm.`model_name_en` AS model_name_en,
  ro.`pickup_time` AS pickup_time_utc,
  ro.`dropoff_time` AS dropoff_time_utc
FROM
  `rental_vehicle_range` rvr
  INNER JOIN `rental_order` ro ON ro.`order_id` = rvr.`document_id`
  LEFT JOIN `vehicle_model` vm ON vm.`id` = ro.`appoint_model_id`
  LEFT JOIN `platform_order` po ON po.`order_code` = ro.`order_code`
  LEFT JOIN `platform_order_customer` poc ON poc.`order_id` = po.`id`
  LEFT JOIN `platform_partner` pp ON pp.`id` = ro.`partner_id`
WHERE
  rvr.`active` = 1
  AND rvr.`deleted` = 0
  AND rvr.`status` = 1
  AND rvr.`document_type` = 1
  AND rvr.`delay_end_time` > UTC_TIMESTAMP()
  AND rvr.`vendor_id` = :tenant_id
ORDER BY
  ro.`pickup_time` ASC,
  po.`order_time` DESC;
```

### 6.3 应用层聚合输出

脚本基于明细结果生成：

- `summary.total_overbooking_orders`
- `summary.p0_count`
- `summary.p1_count`
- `summary.p2_count`
- `summary.by_franchisee[]`
- `summary.by_ota_channel[]`
- `summary.top_urgent_orders[]`

### 6.4 应用层衍生字段

```text
customer_name = trim(first_name + " " + last_name)
hours_to_pickup = floor((pickup_time_local - run_at_local) / 3600)
risk_level = P0 / P1 / P2
customer_email_masked = a***@example.com
```

---

## 7. LLM 调用方案（百炼 / OpenAI-Compatible 中转站）

### 7.1 提供方策略

本方案建议把 LLM 设计成**可插拔提供方**，至少支持两种模式：

| 模式 | 说明 | 适用场景 |
|---|---|---|
| `aliyun_dashscope` | 直接调用阿里云百炼 / DashScope | 优先考虑阿里云内生态、网络更稳 |
| `openai_compatible` | 调用外部 OpenAI-Compatible 网关或自建中转站 | 公司已有统一 AI 网关，或希望接入 `gpt-5.4` 等外部模型 |

### 7.2 推荐抽象层

统一配置项建议如下：

```env
LLM_PROVIDER=openai_compatible
LLM_BASE_URL=https://<relay-host>/v1
LLM_API_KEY=******
LLM_MODEL=gpt-5.4
LLM_WIRE_API=responses
LLM_REASONING_EFFORT=xhigh
LLM_DISABLE_RESPONSE_STORAGE=true
```

说明：

- `LLM_PROVIDER`：`aliyun_dashscope` 或 `openai_compatible`
- `LLM_BASE_URL`：中转站入口，推荐使用 `https://.../v1`
- `LLM_API_KEY`：统一在业务脚本里使用这个变量名，避免和中转站内部实现耦合
- `LLM_WIRE_API`：优先使用 `responses`，便于适配新模型能力
- `LLM_REASONING_EFFORT`：建议支持 `minimal/low/medium/high/xhigh`，若中转站不支持则自动回退
- `LLM_DISABLE_RESPONSE_STORAGE=true`：若上游支持 `store=false`，则关闭响应存储

> 你提供的这类配置本质上是可行的，但业务脚本层不建议直接复用 `env_key = "ANTHROPIC_API_KEY"` 这类中转站内部命名。脚本侧统一读 `LLM_API_KEY` 更清晰。

### 7.3 OpenAI-Compatible 中转站接入约束

- 中转站需支持标准 Bearer Token 鉴权。
- `base_url` 应以 `/v1` 结尾。
- 若目标模型是 `gpt-5.4` 这类更适合 `Responses API` 的模型，优先走 `responses` 接口。
- 若中转站仅支持 `chat.completions`，脚本可回退到兼容模式。
- 若中转站地址是 `http://IP:PORT`，技术上可用，但生产环境更推荐 `https`。
- 若中转站部署在公网，需额外评估密钥泄露、链路加密、访问控制和日志脱敏。

### 7.4 与你当前中转站配置的映射关系

若当前已有类似如下网关配置：

```toml
model_provider = "crs"
model = "gpt-5.4"
model_reasoning_effort = "xhigh"
disable_response_storage = true
preferred_auth_method = "apikey"

[model_providers.crs]
base_url = "http://<relay-host>:3000/v1"
wire_api = "responses"
requires_openai_auth = true
```

则在本日报脚本中的推荐映射为：

| 网关配置 | 日报脚本配置 |
|---|---|
| `model_provider = "crs"` | `LLM_PROVIDER=openai_compatible` |
| `model = "gpt-5.4"` | `LLM_MODEL=gpt-5.4` |
| `model_reasoning_effort = "xhigh"` | `LLM_REASONING_EFFORT=xhigh` |
| `disable_response_storage = true` | `LLM_DISABLE_RESPONSE_STORAGE=true` |
| `preferred_auth_method = "apikey"` | 默认使用 `Authorization: Bearer <LLM_API_KEY>` |
| `base_url = "http://<relay-host>:3000/v1"` | `LLM_BASE_URL=http://<relay-host>:3000/v1` |
| `wire_api = "responses"` | `LLM_WIRE_API=responses` |
| `requires_openai_auth = true` | 使用 OpenAI-Compatible 鉴权方式 |

> 注意：若网关内部使用 `OPENAI_API_KEY`、`ANTHROPIC_API_KEY` 等不同环境变量名，那是网关自身实现细节；日报脚本侧统一只保留 `LLM_API_KEY`。

### 7.5 调用链路

```mermaid
sequenceDiagram
    participant ECS as ECS Report Runner
    participant RDS as RDS MySQL
    participant LLM as LLM Provider
    participant OSS as OSS
    participant Feishu as Feishu App

    ECS->>RDS: 查询 overbooking 明细
    RDS-->>ECS: 返回明细数据
    ECS->>ECS: 聚合、分级、脱敏
    ECS->>OSS: 上传 xlsx
    OSS-->>ECS: 返回 object key
    ECS->>OSS: 生成签名下载链接
    ECS->>LLM: 发送聚合 JSON
    LLM-->>ECS: 返回中文摘要
    ECS->>Feishu: 发送卡片消息/文本
```

### 7.6 推荐输入 JSON

```json
{
  "report_date": "2026-03-24",
  "timezone": "Asia/Shanghai",
  "total_overbooking_orders": 18,
  "p0_count": 2,
  "p1_count": 6,
  "p2_count": 10,
  "by_franchisee": [
    { "franchisee_name": "加盟商A", "count": 8 },
    { "franchisee_name": "加盟商B", "count": 5 }
  ],
  "by_ota_channel": [
    { "ota_channel": "Trip.com", "count": 9 },
    { "ota_channel": "Booking.com", "count": 4 }
  ],
  "top_urgent_orders": [
    {
      "order_code": "RO20260324001",
      "ota_channel": "Trip.com",
      "franchisee_name": "加盟商A",
      "model_name_en": "Toyota Corolla",
      "pickup_time_local": "2026-03-24 13:00",
      "hours_to_pickup": 4,
      "risk_level": "P1"
    }
  ]
}
```

### 7.7 LLM 使用原则

- LLM 只负责总结，不负责计算。
- 所有统计数字必须先由程序算好。
- 明细进入 LLM 前必须脱敏。
- LLM 失败时必须回退到固定模板，不得阻断日报发送。

### 7.8 推荐 Prompt

**System Prompt**

```text
你是租车运营 overbooking 日报助手。
你只能基于输入 JSON 输出中文总结，不允许编造未提供的数据。
请输出：
1. 一段 80-150 字概述
2. 3 条重点风险
3. 2 条处理建议
若 total_overbooking_orders = 0，请明确说明“今日无 overbooking 待排订单”。
```

**User Prompt**

```text
请根据以下 JSON 生成日报总结，重点关注：
1. 总 overbooking 数量
2. P0 数量
3. 24 小时内 P1 数量
4. 最集中的加盟商
5. 最集中的 OTA 渠道
6. 是否存在需要立即人工介入的订单

{{aggregated_json}}
```

### 7.9 Python 调用示例

#### 方案 A：OpenAI-Compatible `Responses API`

> 适用于自建中转站或外部 OpenAI-Compatible 网关，且其支持 `responses` 接口。

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url=os.environ["LLM_BASE_URL"],
)

response = client.responses.create(
    model=os.environ["LLM_MODEL"],
    reasoning={"effort": os.getenv("LLM_REASONING_EFFORT", "medium")},
    store=os.getenv("LLM_DISABLE_RESPONSE_STORAGE", "true").lower() != "true",
    input=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ],
)

summary_text = response.output_text
```

#### 方案 B：兼容 `chat.completions`

> 若上游只支持 `chat.completions`，则回退到兼容模式。

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url=os.environ["LLM_BASE_URL"],
)

resp = client.chat.completions.create(
    model=os.environ["LLM_MODEL"],
    temperature=0.2,
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ],
    timeout=20,
)

summary_text = resp.choices[0].message.content
```

#### 方案 C：阿里云 DashScope

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.getenv(
        "DASHSCOPE_BASE_URL",
        "https://dashscope.aliyuncs.com/compatible-mode/v1",
    ),
)

resp = client.chat.completions.create(
    model=os.environ["LLM_MODEL"],
    temperature=0.2,
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ],
    timeout=20,
)

summary_text = resp.choices[0].message.content
```

### 7.10 中转站模式下的额外建议

- 将 `LLM_PROVIDER`、`LLM_BASE_URL`、`LLM_MODEL` 做成环境变量，不要写死在代码里。
- 业务代码统一使用 `LLM_API_KEY`，由部署环境负责把真实密钥注入。
- 若中转站支持 OpenAI 的 `Responses API`，优先选择它以支持更完整的新模型能力。
- 若 `reasoning_effort = xhigh` 导致耗时过长，可为日报场景降到 `medium` 或 `high`。
- 日报是低并发场景，不建议为了这类任务额外引入复杂的会话状态保存。

### 7.11 失败降级

LLM 调用失败时走固定模板：

```text
今日 overbooking 待排订单共 {{total}} 单，其中 P0 {{p0}} 单，24 小时内 P1 {{p1}} 单。
待排主要集中在加盟商：{{top_franchisees}}；OTA 渠道：{{top_ota_channels}}。
请优先处理 P0/P1 订单，避免影响当日履约。
```

---

## 8. 可下载 Excel 文件方案

### 8.1 目标

日报不只要“发消息”，还要能让群内人员点击下载 Excel。

推荐链路：

`本地生成 xlsx -> 上传 OSS 私有 Bucket -> 生成签名 URL -> 放入飞书消息`

### 8.2 Excel 内容设计

| Sheet | 内容 |
|---|---|
| `Summary` | 总数、P0/P1/P2、加盟商分布、OTA 渠道分布、生成时间 |
| `Detail` | overbooking 明细 |
| `Meta` | SQL 版本、脚本版本、运行耗时、行数、对象地址 |

### 8.3 文件命名

```text
overbooking_report_YYYYMMDD_0900_Asia-Shanghai.xlsx
```

### 8.4 生成逻辑

1. Python 使用 `openpyxl` 或 `xlsxwriter` 生成 Excel。
2. `Summary` 页写入统计数据。
3. `Detail` 页写入明细并按风险上色：
   - `P0` 红色
   - `P1` 黄色
   - `P2` 默认
4. 文件暂存到本地目录，如 `/opt/overbooking-report/output/`。

### 8.5 上传 OSS 并生成下载链接

推荐使用 OSS 私有 Bucket：

- Bucket 权限：`private`
- 对象 Key 示例：

```text
reports/overbooking/{tenant_id}/{yyyy}/{mm}/{dd}/overbooking_report_20260324_0900.xlsx
```

上传完成后：

1. 获取 `object_key`
2. 生成 GET 签名 URL
3. 设置失效时间，例如 `7 天`
4. 将下载链接放到飞书卡片消息里

### 8.6 Python 伪代码

```python
local_file = build_excel(report_data)
object_key = upload_to_oss(local_file, bucket_name, object_key)
download_url = generate_presigned_get_url(
    bucket_name=bucket_name,
    object_key=object_key,
    expires_in=604800,
)
```

### 8.7 失败回退

- 若 Excel 生成失败：仍发送纯文本日报，并注明“附件生成失败”。
- 若 OSS 上传失败：仍发送纯文本日报，并注明“下载链接生成失败”。
- 若飞书原生文件上传后续启用，可补充第二种模式：
  - `mode=oss_link`
  - `mode=feishu_file`

---

## 9. 飞书应用接入方案

### 9.1 推荐模式

本期推荐 **飞书应用（App）模式** 作为主路径，webhook 作为备用路径。

原因：

- App 模式后续更容易支持发送卡片、文件、@人员。
- 适合后续做更细粒度权限和审计。

### 9.2 认证流程

1. 用 `app_id + app_secret` 获取 `tenant_access_token`
2. 用 `tenant_access_token` 调用消息发送接口
3. 若启用飞书原生文件模式，再调用文件上传接口

### 9.3 当前可用应用配置

基于当前提供信息，飞书应用可使用：

- `FEISHU_APP_ID=cli_a93d75578fba1cc5`
- `FEISHU_APP_SECRET`：已提供，**运行时通过环境变量注入，不建议明文写入仓库**

### 9.4 消息内容建议

```text
【Overbooking AI 日报】2026-03-24 09:00

- 总 overbooking：18 单
- P0（已到/已过取车时间）：2 单
- P1（24 小时内取车）：6 单
- Top 加盟商：加盟商A(8)、加盟商B(5)
- Top OTA 渠道：Trip.com(9)、Booking.com(4)

AI 摘要：
今日 overbooking 主要集中在加盟商A，且 Trip.com 来源订单占比最高。当前已有 2 单进入 P0，需要立即人工介入；另有 6 单将在 24 小时内取车，建议优先按取车时间升序处理。

Excel 下载：
https://oss-example-signed-url
```

### 9.5 发送模式

| 模式 | 说明 | 推荐度 |
|---|---|---|
| `app_card_with_oss_link` | 飞书卡片中放 OSS 签名下载链接 | **推荐** |
| `app_file_upload` | 先上传飞书文件，再发文件消息 | 后续增强 |
| `webhook_text` | 只发文本和链接 | 兜底 |

---

## 10. 调度、幂等与失败处理

### 10.1 调度

推荐 cron：

```cron
0 9 * * * /usr/bin/python3 /opt/overbooking-report/main.py >> /var/log/overbooking-report.log 2>&1
```

### 10.2 幂等键

```text
overbooking-report:{tenant_id}:{report_date}:{timezone}
```

### 10.3 失败处理

| 阶段 | 失败策略 |
|---|---|
| DB 查询失败 | 重试 3 次，仍失败则发告警 |
| Excel 生成失败 | 回退为纯文本日报 |
| OSS 上传失败 | 回退为纯文本日报 |
| LLM 失败 | 使用模板摘要 |
| 飞书发送失败 | 指数退避重试 3 次 |

### 10.4 推荐日志字段

- `run_id`
- `tenant_id`
- `report_date`
- `detail_row_count`
- `p0_count`
- `p1_count`
- `top_franchisee`
- `top_ota_channel`
- `excel_object_key`
- `llm_status`
- `feishu_status`

---

## 11. 安全建议

- 数据库账号使用只读权限。
- `tenant_id` 固定配置，不允许跨租户跑数。
- OSS Bucket 使用私有权限，不开放公共读。
- 飞书 `app_secret`、LLM API Key、数据库密码统一走环境变量或 Secret Manager。
- 报表进入 LLM 前必须脱敏。
- 本地临时文件保留 `7-30` 天后自动清理。
- 若 API Key 曾在聊天、文档、截图或仓库中明文暴露，应立即轮换，不继续复用。

---

## 12. 推荐目录结构

```text
ops/overbooking_report/
  main.py
  config.py
  db.py
  models.py
  queries/
    detail.sql
  services/
    aggregator.py
    risk_classifier.py
    excel_exporter.py
    oss_uploader.py
    llm_summarizer.py
    feishu_client.py
  templates/
    fallback_summary.txt
  output/
  logs/
  .env.example
```

---

## 13. 示例配置

```env
APP_ENV=prod
REPORT_TIMEZONE=Asia/Shanghai
TENANT_ID=10001

DB_HOST=xxx.mysql.rds.aliyuncs.com
DB_PORT=3306
DB_NAME=xxx
DB_USER=report_readonly
DB_PASSWORD=******

OSS_ENDPOINT=oss-cn-hangzhou.aliyuncs.com
OSS_BUCKET=tenant-overbooking-report
OSS_REGION=cn-hangzhou
OSS_ACCESS_KEY_ID=******
OSS_ACCESS_KEY_SECRET=******
OSS_URL_EXPIRE_SECONDS=604800
REPORT_OUTPUT_DIR=/opt/overbooking-report/output

# 方案 A：阿里云百炼 / DashScope
# LLM_PROVIDER=aliyun_dashscope
# DASHSCOPE_API_KEY=******
# DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
# LLM_MODEL=qwen-max

# 方案 B：OpenAI-Compatible 中转站
LLM_PROVIDER=openai_compatible
# 若当前只有 http://<relay-host>:3000/v1，也可先用于测试；生产更建议 HTTPS
LLM_BASE_URL=https://<relay-host>/v1
LLM_API_KEY=******
LLM_MODEL=gpt-5.4
LLM_WIRE_API=responses
LLM_REASONING_EFFORT=xhigh
LLM_DISABLE_RESPONSE_STORAGE=true

FEISHU_MODE=app_card_with_oss_link
FEISHU_APP_ID=cli_a93d75578fba1cc5
FEISHU_APP_SECRET=******  # 使用你当前提供的 secret，但运行时注入，不写死在代码仓库
FEISHU_CHAT_ID=oc_xxx
FEISHU_WEBHOOK=https://open.feishu.cn/open-apis/bot/v2/hook/xxxx  # 可选兜底
```

---

## 14. 分阶段实施建议

### 14.1 Phase 1: 最小闭环

1. 明细 SQL 查询
2. 风险分级
3. Excel 生成
4. OSS 下载链接
5. 飞书应用发送固定模板摘要

### 14.2 Phase 2: AI 增强

1. LLM 自动摘要
2. OpenAI-Compatible 中转站支持
3. 飞书卡片优化
4. Top 加盟商 / OTA 渠道自动洞察

### 14.3 Phase 3: 运营增强

1. 每小时增量 P0/P1 提醒
2. 加盟商维度拆分日报
3. 历史趋势报表

---

## 15. 验收标准

| # | 验收项 | 标准 |
|---|---|---|
| 1 | 自动执行 | 每天 `09:00` 自动触发 |
| 2 | 口径清晰 | `tenant_id = vendor_id`，加盟商与 OTA 渠道拆开展示 |
| 3 | 风险分级 | `P0/P1/P2` 计算正确 |
| 4 | Excel 可下载 | 飞书消息中可点击下载 Excel |
| 5 | LLM 可降级 | LLM 失败仍能发日报 |
| 6 | 飞书可送达 | 飞书应用模式稳定发出消息 |
| 7 | 可补跑 | 支持指定日期补跑或重发 |

---

## 16. 待确认事项

- `rvr.status = 1` 是否就是 overbooking 唯一业务口径。
- 飞书群的 `chat_id` 是否已确定。
- Excel 下载是否只要 OSS 链接即可，还是还要补飞书原生文件。
- LLM 最终使用百炼还是外部 OpenAI-Compatible 中转站。
- 若使用中转站，最终是否要求 `responses` 接口、`reasoning_effort` 和 `https`。

---

## 附录 A：当前人工执行 SQL（原始记录）

```sql
## 待排汇总
SELECT
  iv.`name`,
  count(1) as '待排数'
FROM
  `rental_vehicle_range` rvr
  LEFT JOIN `platform_partner`  iv on iv.id = rvr.`partner_id`
WHERE
  rvr.`active` = 1
  and rvr.`deleted` = 0
  and rvr.`status` = 1
  and rvr.`delay_end_time` > NOW()
GROUP BY
  iv.`name`
order by
  count(1) desc;


-- 待排明细

SELECT
  ix.name,
  po.source_order_code AS '平台订单号',
  po.source_channel as '来源渠道',
  DATE_ADD(po.order_time, INTERVAL 8 HOUR) AS `下单日期(UTC+8)`,
  poc.last_name,
  poc.first_name,
  poc.email,
  ro.`order_code`,
  vm.`model_name_en`,
  ro.`pickup_time`,
  ro.`dropoff_time`
FROM
  rental_order ro
  LEFT JOIN `vehicle_model` vm ON ro.`appoint_model_id` = vm.id
  LEFT JOIN `platform_order` po ON po.order_code = ro.order_code
  LEFT JOIN `platform_order_customer` poc ON poc.order_id = po.id
  LEFT JOIN `platform_partner` ix ON ix.id = ro.`partner_id`
WHERE
  ro.`order_id` IN (
    SELECT
      rvr.document_id
    FROM
      `rental_vehicle_range` rvr
    WHERE
      rvr.`active` = 1
      and rvr.`deleted` = 0
      and rvr.`status` = 1
      and rvr.`delay_end_time` > NOW()
      and rvr.`document_type` = 1
  )
ORDER BY
  DATE_ADD(po.order_time, INTERVAL 8 HOUR) DESC;
```
