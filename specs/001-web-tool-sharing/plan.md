# 實作計劃：網頁工具分享平台

**分支**：`001-web-tool-sharing` | **日期**：2026-01-05 | **規格書**：[spec.md](spec.md)
**輸入**：功能規格書 `/specs/001-web-tool-sharing/spec.md`

**備註**：此模板由 `/speckit.plan` 指令填充。

## 摘要

建立一個網頁工具分享平台，允許使用者上傳網頁工具網址供他人發現和使用。平台包含使用者註冊/登入、工具上傳、主畫廊展示，以及基於點擊次數的追蹤與排序功能。採用 Vue3 前端 + FastAPI 後端 + MariaDB 資料庫的技術架構。

## 技術上下文

**語言/版本**：Python 3.11（後端）、TypeScript 5.x（前端）  
**主要依賴**：
- 前端：Vue 3、Vue Router、Pinia（狀態管理）、Axios
- 後端：FastAPI、SQLAlchemy 2.0、Pydantic v2、python-jose（JWT）、passlib（密碼雜湊）
- 資料庫：MariaDB 10.11+

**儲存**：MariaDB（關聯式資料庫）  
**測試**：pytest（後端）、Vitest（前端）  
**目標平台**：現代網頁瀏覽器（Chrome、Firefox、Safari、Edge 最近 2 個版本）  
**專案類型**：web（前後端分離架構）  
**效能目標**：
- API 回應時間 < 500ms（p95）
- 主畫廊載入 1000 個工具 < 3 秒
- 排序操作 < 1 秒

**限制**：
- 記憶體使用 < 256MB（後端服務）
- 支援同時 100 個並發使用者

**規模/範圍**：
- 初期目標：1000 個工具、500 個註冊使用者
- 預期每日活躍使用者：100 人

## Constitution Check

*門檻：必須在 Phase 0 研究前通過。Phase 1 設計後重新檢查。*

- [x] **程式碼品質**：使用 ruff 進行 linting 和格式化；後端使用 Python type hints 和 docstrings；前端使用 TypeScript 確保型別安全；函數複雜度控制在 50 行以內。
- [x] **測試標準**：後端使用 pytest 進行單元與整合測試；前端使用 Vitest；目標覆蓋率 ≥80%；所有測試必須確定性執行。
- [x] **UX 一致性**：Vue 3 組件命名遵循 PascalCase；API 端點遵循 RESTful 命名；錯誤訊息提供可操作指引；所有 UI 文字使用繁體中文。
- [x] **效能**：API 回應 < 500ms；畫廊載入 < 3 秒（1000 工具）；排序操作 < 1 秒；長時間操作顯示載入指示器。
- [x] **文件語言**：所有規格書、計劃書和使用者文件使用繁體中文（zh-TW）撰寫。

## 專案結構

### 文件（此功能）

```text
specs/001-web-tool-sharing/
├── plan.md              # 此檔案（/speckit.plan 指令輸出）
├── research.md          # Phase 0 輸出
├── data-model.md        # Phase 1 輸出
├── quickstart.md        # Phase 1 輸出
├── contracts/           # Phase 1 輸出
│   └── openapi.yaml     # API 規格
└── tasks.md             # Phase 2 輸出（/speckit.tasks 指令產生）
```

### 原始碼（專案根目錄）

```text
backend/
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── auth.py          # 身份驗證端點
│   │   ├── tools.py         # 工具 CRUD 和按讚端點
│   │   ├── deps.py          # 依賴注入
│   │   └── health.py        # 健康檢查端點
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py          # 使用者模型
│   │   ├── web_tool.py      # 網頁工具模型
│   │   ├── click_event.py   # 點擊事件模型
│   │   └── like_event.py    # 按讚事件模型
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py  # 身份驗證邏輯
│   │   ├── tool_service.py  # 工具業務邏輯
│   │   ├── click_service.py # 點擊追蹤邏輯
│   │   ├── like_service.py  # 按讚邏輯
│   │   └── scheduler.py     # 定時任務排程
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py          # Pydantic schemas
│   │   ├── tool.py
│   │   ├── click.py
│   │   └── like.py          # 按讚 schemas
│   ├── core/
│   │   ├── config.py        # 設定管理
│   │   ├── security.py      # JWT 和密碼處理
│   │   └── database.py      # 資料庫連線
│   └── main.py              # FastAPI 應用入口
├── tests/
│   ├── unit/
│   ├── integration/
│   └── conftest.py
├── requirements.txt
└── pyproject.toml

frontend/
├── src/
│   ├── components/
│   │   ├── common/          # 共用組件
│   │   ├── auth/            # 登入/註冊組件
│   │   ├── tools/           # 工具卡片、列表組件
│   │   └── gallery/         # 畫廊相關組件
│   ├── pages/
│   │   ├── LoginPage.vue
│   │   ├── RegisterPage.vue
│   │   ├── GalleryPage.vue
│   │   └── UploadPage.vue
│   ├── stores/
│   │   ├── auth.ts          # 身份驗證狀態
│   │   └── tools.ts         # 工具狀態
│   ├── services/
│   │   └── api.ts           # API 客戶端
│   ├── router/
│   │   └── index.ts         # Vue Router 設定
│   ├── App.vue
│   └── main.ts
├── tests/
│   └── unit/
├── package.json
├── vite.config.ts
└── tsconfig.json
```

**結構決策**：採用前後端分離架構（Option 2: Web application），前端使用 Vue 3 + Vite，後端使用 FastAPI，資料庫使用 MariaDB。此結構支援獨立部署和擴展。

## 複雜度追蹤

> Constitution Check 已全部通過，無需填寫違規說明。

| 違規項目 | 必要原因 | 拒絕更簡單替代方案的理由 |
|----------|----------|--------------------------|
| 無 | - | - |
