# 技術研究報告：網頁工具分享平台

**日期**：2026-01-05  
**功能分支**：`001-web-tool-sharing`

## 研究摘要

本文件記錄了 Vue 3 + FastAPI + MariaDB 網頁應用程式的技術最佳實踐研究結果。

---

## 1. FastAPI 身份驗證

### 決策：JWT Token 存取 + 重新整理 Token 模式

**理由**：
- FastAPI 原生整合 `python-jose` 提供高效的 JWT 編碼/解碼
- 無狀態身份驗證對於 100 個並發使用者的目標更具擴展性
- 短期存取 Token（30 分鐘）+ 長期重新整理 Token（7 天）平衡安全性與使用者體驗
- `passlib[bcrypt]` 使用成本因子 12 是業界密碼雜湊標準

**實作配置**：

| 元件 | 方法 |
|------|------|
| 密碼雜湊 | `passlib.context.CryptContext(schemes=["bcrypt"], deprecated="auto")` |
| JWT 函式庫 | `python-jose[cryptography]` 使用 HS256 演算法 |
| Token 儲存 | 存取 Token 存於記憶體（Pinia），重新整理 Token 存於 httpOnly cookie |
| 工作階段過期 | 存取：30 分鐘，重新整理：7 天 |

**考慮的替代方案**：

| 替代方案 | 未選擇原因 |
|----------|-----------|
| 使用 Redis 的工作階段式驗證 | 增加基礎設施複雜度；對 100 並發使用者來說過度設計 |
| 僅使用 OAuth2 密碼流程 | 無重新整理機制導致使用者體驗差（頻繁重新登入） |
| 使用 `PyJWT` 取代 `python-jose` | `python-jose` 與 FastAPI 生態系統整合更佳 |
| 使用 Argon2 取代 bcrypt | bcrypt 支援更廣泛；Argon2 需要額外 C 依賴 |

---

## 2. SQLAlchemy 2.0 與 MariaDB

### 決策：同步 SQLAlchemy 2.0 搭配連線池

**理由**：
- 對於 100 並發使用者，同步 SQLAlchemy 搭配適當連線池已足夠
- 非同步 SQLAlchemy 增加複雜度但在此規模下無對等效益
- MariaDB Connector/Python 或 PyMySQL 是成熟且經過充分測試的驅動程式
- SQLAlchemy 2.0 新查詢風格提供更好的型別提示和 IDE 支援

**連線池配置**：

| 設定 | 值 | 理由 |
|------|-----|------|
| `pool_size` | 10 | 正常負載的基本連線數 |
| `max_overflow` | 20 | 處理流量尖峰 |
| `pool_timeout` | 30s | 防止無限等待 |
| `pool_recycle` | 1800s | 防止 MariaDB 的 wait_timeout 斷線 |
| `pool_pre_ping` | True | 使用前驗證連線 |

**模型關係**：

```text
User (1) ──────< (N) WebTool
WebTool (1) ────< (N) ClickEvent
```

- 使用 `relationship()` 搭配 `back_populates` 實現雙向存取
- 使用 `lazy="selectin"` 預防可預測的 N+1 查詢問題
- 建立索引：`web_tool.uploader_id`、`web_tool.total_clicks`、`web_tool.monthly_clicks`、`click_event.tool_id`、`click_event.clicked_at`

**Alembic 遷移策略**：
- 開發時使用 `alembic revision --autogenerate`
- 套用前手動審查所有生成的遷移
- 遷移檔案存放於 `backend/alembic/versions/`
- 使用描述性修訂訊息：`add_monthly_clicks_to_web_tool`

**考慮的替代方案**：

| 替代方案 | 未選擇原因 |
|----------|-----------|
| 非同步 SQLAlchemy（`asyncpg`） | MariaDB 非同步支援不如 PostgreSQL 成熟；複雜度開銷 |
| 原始 SQL 查詢 | 失去 ORM 優勢，較難維護 |
| Tortoise ORM | 生態系統較不成熟，學習資源較少 |
| SQLModel | 好選項，但 SQLAlchemy 2.0 在生產環境更經過驗證 |

---

## 3. Vue 3 與 Pinia

### 決策：Pinia 搭配 Composition API 模式 + Axios 攔截器

**理由**：
- Pinia 是官方 Vue 3 狀態管理器，取代 Vuex
- Composition API stores 提供更好的 TypeScript 推斷
- Axios 攔截器透明處理 Token 重新整理

**Store 結構**：

```text
stores/
├── auth.ts      # 使用者狀態、登入/登出動作
├── tools.ts     # 網頁工具列表、CRUD
└── index.ts     # Store 匯出
```

**關鍵模式**：

| 模式 | 實作 |
|------|------|
| Token 重新整理 | Axios 回應攔截器捕捉 401、佇列請求、重新整理 Token、重試 |
| 持久化驗證 | 存取 Token 存於 Pinia；重新整理 Token 持久化為 httpOnly cookie |
| 路由守衛 | `router.beforeEach()` 在受保護路由前檢查 `authStore.isAuthenticated` |
| API 基礎 URL | 環境變數 `VITE_API_BASE_URL` |

**路由守衛策略**：
- 公開路由：`/`、`/login`、`/register`
- 受保護路由：`/upload`、`/profile`
- 基於 meta 的守衛：`{ meta: { requiresAuth: true } }`

**考慮的替代方案**：

| 替代方案 | 未選擇原因 |
|----------|-----------|
| Vuex 4 | 已過時；Pinia 是推薦的繼任者 |
| 不使用 Pinia 的 Composables | 失去集中狀態優勢，較難除錯 |
| 使用 `fetch` 取代 Axios | Axios 為 Token 處理提供更好的攔截器 API |
| Token 存於 localStorage | 易受 XSS 攻擊；httpOnly cookies 對重新整理 Token 更安全 |

---

## 4. 點擊追蹤實作

### 決策：混合計數器策略搭配每小時速率限制

**理由**：
- 規格要求：同一 IP/使用者對同一工具每小時只計一次
- 直接在 `WebTool` 表更新計數器避免昂貴的聚合運算
- 獨立的 `ClickEvent` 表提供審計軌跡和分析能力

**速率限制策略**：

| 方法 | 實作 |
|------|------|
| 鍵格式 | `click:{tool_id}:{user_id 或 ip}` |
| 儲存 | 資料庫支援（持久性）或 Redis（效能） |
| 檢查 | 遞增前查詢過去一小時內是否有點擊 |
| 大規模 | 考慮使用 Redis 搭配 TTL=3600s 實現 O(1) 查詢 |

**計數器更新模式**：

```sql
-- 原子遞增（單一查詢，無競爭條件）
UPDATE web_tools 
SET total_clicks = total_clicks + 1,
    monthly_clicks = monthly_clicks + 1
WHERE id = :tool_id
```

**月度重置排程**：

| 選項 | 實作 |
|------|------|
| Cron 作業 | 外部 cron 在每月 1 日 UTC+8 午夜執行 |
| APScheduler | 程序內排程器使用 `CronTrigger(day=1, hour=0, timezone='Asia/Taipei')` |
| 資料庫事件 | MariaDB Event Scheduler（可攜性較差） |

**建議**：在此規模使用 APScheduler 搭配 BackgroundScheduler 以求簡單。

**考慮的替代方案**：

| 替代方案 | 未選擇原因 |
|----------|-----------|
| 從 ClickEvent 即時聚合 | 對 1000 個工具的畫廊顯示太慢 |
| Redis 處理所有計數器 | 增加基礎設施；資料庫對 100 使用者已足夠 |
| 滑動視窗速率限制 | 更複雜；固定 1 小時視窗符合規格 |
| 客戶端速率限制 | 容易繞過；必須在伺服器端 |

---

## 5. API 設計

### 決策：RESTful 端點搭配標準錯誤格式

**端點命名慣例**：

| 資源 | 端點 | 方法 |
|------|------|------|
| 驗證 | `/api/v1/auth/register` | POST |
| | `/api/v1/auth/login` | POST |
| | `/api/v1/auth/logout` | POST |
| | `/api/v1/auth/refresh` | POST |
| 工具 | `/api/v1/tools` | GET（列表）、POST（建立） |
| | `/api/v1/tools/{id}` | GET、PUT、DELETE |
| | `/api/v1/tools/{id}/click` | POST |
| 使用者 | `/api/v1/users/me` | GET |
| | `/api/v1/users/me/tools` | GET |

**錯誤回應格式**：

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "工具名稱不得超過 50 字元",
    "details": [
      { "field": "name", "message": "超過最大長度限制" }
    ]
  }
}
```

**標準錯誤碼**：

| HTTP 狀態 | 代碼 | 用途 |
|-----------|------|------|
| 400 | `VALIDATION_ERROR` | 無效輸入 |
| 401 | `UNAUTHORIZED` | 缺少/無效 Token |
| 403 | `FORBIDDEN` | Token 有效但無權限 |
| 404 | `NOT_FOUND` | 資源不存在 |
| 409 | `CONFLICT` | 重複 URL 上傳 |
| 429 | `RATE_LIMITED` | 請求過多 |

**畫廊分頁**：

| 參數 | 預設 | 最大 | 描述 |
|------|------|------|------|
| `page` | 1 | - | 頁碼（從 1 開始） |
| `per_page` | 20 | 100 | 每頁項目數 |
| `sort_by` | `created_at` | - | `total_clicks`、`monthly_clicks`、`created_at` |
| `order` | `desc` | - | `asc`、`desc` |

**回應格式**：

```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total_items": 1000,
    "total_pages": 50
  }
}
```

**考慮的替代方案**：

| 替代方案 | 未選擇原因 |
|----------|-----------|
| GraphQL | 對此簡單 CRUD 應用過度設計；增加客戶端複雜度 |
| 游標式分頁 | 偏移量對 1000 項目更簡單且足夠 |
| HATEOAS | 對單一客戶端 SPA 過度工程 |
| 巢狀路由（`/users/{id}/tools`） | 扁平路由更簡單；使用查詢參數過濾 |

---

## 決策摘要表

| 領域 | 決策 | 關鍵理由 |
|------|------|----------|
| 驗證 | JWT + 重新整理 Token | 無狀態、可擴展、良好 UX |
| 資料庫 | 同步 SQLAlchemy 2.0 + 連線池 | 符合規模需求、比非同步更簡單 |
| 狀態管理 | Pinia + Axios 攔截器 | 官方 Vue 3 解決方案、透明 Token 處理 |
| 點擊追蹤 | 資料庫速率限制檢查 + 原子計數器 | 持久、準確、防止濫用 |
| API | REST + 偏移量分頁 | 簡單、廣為理解、符合需求 |
