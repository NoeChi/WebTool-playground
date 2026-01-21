# 任務清單：網頁工具分享平台

**輸入**：設計文件來自 `/specs/001-web-tool-sharing/`  
**前置需求**：plan.md（必須）、spec.md（使用者故事必須）、research.md、data-model.md、contracts/

**測試**：此任務清單不包含測試任務（未在規格中明確要求）。

**組織**：任務按使用者故事分組，以便獨立實作和測試每個故事。

## 格式說明：`[ID] [P?] [Story?] 描述`

- **[P]**：可平行執行（不同檔案、無依賴）
- **[Story]**：此任務屬於哪個使用者故事（如 US1、US2、US3、US4）
- 描述中包含確切的檔案路徑

## 路徑慣例

本專案為 **Web 應用程式**（前後端分離）：
- **後端**：`backend/src/`、`backend/tests/`
- **前端**：`frontend/src/`、`frontend/tests/`

---

## Phase 1: Setup（設置階段）

**目的**：專案初始化和基本結構

- [x] T001 建立專案目錄結構（backend/、frontend/）
- [x] T002 [P] 初始化後端 Python 專案，建立 backend/pyproject.toml 和 backend/requirements.txt
- [x] T003 [P] 初始化前端 Vue 3 專案，建立 frontend/package.json 和 frontend/vite.config.ts
- [x] T004 [P] 配置後端 ruff linting 和格式化工具於 backend/pyproject.toml
- [x] T005 [P] 配置前端 ESLint 和 Prettier 於 frontend/
- [x] T006 [P] 建立後端環境變數範本 backend/.env.example
- [x] T007 [P] 建立前端環境變數範本 frontend/.env.example
- [x] T008 建立 Docker Compose 配置用於 MariaDB 開發環境 docker-compose.yml

---

## Phase 2: Foundational（基礎階段）


**目的**：必須在任何使用者故事開始前完成的核心基礎設施

**⚠️ 重要**：此階段完成前，不得開始任何使用者故事的工作

### 後端基礎設施

- [x] T009 建立 FastAPI 應用入口點 backend/src/main.py
- [x] T010 [P] 實作設定管理 backend/src/core/config.py（環境變數、資料庫 URL、JWT 設定）
- [x] T011 [P] 實作資料庫連線和 Session 管理 backend/src/core/database.py（SQLAlchemy 2.0 連線池）
- [x] T012 [P] 實作安全工具 backend/src/core/security.py（密碼雜湊、JWT 編碼/解碼）
- [x] T013 建立 Alembic 遷移框架 backend/alembic/（alembic.ini、env.py）
- [x] T014 [P] 實作標準錯誤回應格式 backend/src/core/exceptions.py
- [x] T015 [P] 實作 API 路由註冊 backend/src/api/__init__.py

### 前端基礎設施

- [x] T016 建立 Vue 3 應用入口點 frontend/src/main.ts 和 frontend/src/App.vue
- [x] T017 [P] 配置 Vue Router frontend/src/router/index.ts（路由守衛框架）
- [x] T018 [P] 建立 Axios API 客戶端 frontend/src/services/api.ts（基礎 URL、攔截器框架）
- [x] T019 [P] 建立共用 UI 組件 frontend/src/components/common/（LoadingSpinner.vue、ErrorMessage.vue）

### 資料庫模型（共用）

- [x] T020 建立 User 模型 backend/src/models/user.py
- [x] T021 建立 WebTool 模型 backend/src/models/web_tool.py
- [x] T022 建立 ClickEvent 模型 backend/src/models/click_event.py
- [x] T022a 建立 LikeEvent 模型 backend/src/models/like_event.py
- [x] T023 建立模型匯出 backend/src/models/__init__.py
- [x] T024 執行初始資料庫遷移 backend/alembic/versions/001_initial.py

**檢查點**：基礎設施就緒 — 使用者故事實作現在可以開始


---

## Phase 3: User Story 1 - 使用者註冊與登入（優先順序：P1）🎯 MVP

**目標**：使用者可以註冊新帳戶並使用帳號密碼登入，獲得 JWT 認證令牌

**獨立測試**：透過註冊新帳戶、登入、登出來驗證身份驗證流程完整運作

### 後端實作

- [x] T025 [P] [US1] 建立身份驗證 Pydantic schemas backend/src/schemas/auth.py（UserCreate、UserLogin、AuthResponse）
- [x] T026 [US1] 實作身份驗證服務 backend/src/services/auth_service.py（註冊、登入、登出、Token 重整）
- [x] T027 [US1] 實作身份驗證 API 端點 backend/src/api/auth.py（POST /register、/login、/logout、/refresh）
- [x] T028 [US1] 實作 JWT 認證依賴 backend/src/api/deps.py（get_current_user）

### 前端實作

- [x] T029 [P] [US1] 建立身份驗證 Store frontend/src/stores/auth.ts（Pinia：登入狀態、Token、使用者資訊）
- [x] T030 [P] [US1] 建立登入頁面 frontend/src/pages/LoginPage.vue
- [x] T031 [P] [US1] 建立註冊頁面 frontend/src/pages/RegisterPage.vue
- [x] T032 [US1] 建立登入表單組件 frontend/src/components/auth/LoginForm.vue（帳號、密碼輸入、驗證）
- [x] T033 [US1] 建立註冊表單組件 frontend/src/components/auth/RegisterForm.vue（帳號、密碼、確認密碼）
- [x] T034 [US1] 實作 Axios Token 攔截器 frontend/src/services/api.ts（自動附加 Token、401 處理、Token 重整）
- [x] T035 [US1] 實作路由守衛 frontend/src/router/index.ts（受保護路由檢查）
- [x] T036 [US1] 建立導覽列組件 frontend/src/components/common/NavBar.vue（顯示登入狀態、登出按鈕）

**檢查點**：此時，使用者故事 1 應該完全可用並可獨立測試 ✅

---

## Phase 4: User Story 2 - 上傳網頁工具（優先順序：P2）

**目標**：已登入使用者可以上傳新的網頁工具，包含網址、名稱和描述


**獨立測試**：登入後點擊上傳按鈕、填寫表單、提交，驗證工具出現在畫廊

### 後端實作

- [x] T037 [P] [US2] 建立工具 Pydantic schemas backend/src/schemas/tool.py（ToolCreate、ToolUpdate、ToolResponse）
- [x] T038 [US2] 實作工具服務 backend/src/services/tool_service.py（建立、讀取、更新、刪除、重複 URL 檢查）
- [x] T039 [US2] 實作工具 API 端點 backend/src/api/tools.py（POST /tools、GET /tools/{id}、PUT、DELETE）

### 前端實作

- [x] T040 [P] [US2] 建立工具 Store frontend/src/stores/tools.ts（Pinia：工具列表、上傳狀態）
- [x] T041 [P] [US2] 建立上傳頁面 frontend/src/pages/UploadPage.vue
- [x] T042 [US2] 建立上傳表單組件 frontend/src/components/tools/UploadForm.vue（URL、名稱、描述輸入、驗證）
- [x] T043 [US2] 實作 URL 驗證邏輯 frontend/src/utils/validators.ts
- [x] T044 [US2] 實作重複 URL 錯誤處理（顯示連結至現有工具）


**檢查點**：此時，使用者故事 1 和 2 都應該獨立運作

---

## Phase 5: User Story 3 - 瀏覽與使用網頁工具（優先順序：P3）

**目標**：所有使用者（包含訪客）可以瀏覽工具畫廊、查看詳情並點擊使用工具

**獨立測試**：訪問主頁、查看工具列表、點擊工具連結、驗證點擊次數增加

### 後端實作

- [x] T045 [P] [US3] 建立點擊 Pydantic schemas backend/src/schemas/click.py（ClickResponse）
- [x] T046 [US3] 實作點擊服務 backend/src/services/click_service.py（記錄點擊、速率限制檢查、計數器更新）
- [x] T047 [US3] 實作工具列表 API 端點 backend/src/api/tools.py（GET /tools 含分頁）
- [x] T048 [US3] 實作點擊追蹤 API 端點 backend/src/api/tools.py（POST /tools/{id}/click）
- [x] T049 [US3] 實作月度點擊重置排程 backend/src/services/scheduler.py（APScheduler，台北時間午夜）

### 前端實作

- [x] T050 [P] [US3] 建立畫廊頁面 frontend/src/pages/GalleryPage.vue
- [x] T051 [P] [US3] 建立工具卡片組件 frontend/src/components/tools/ToolCard.vue（顯示名稱、描述、點擊次數、上傳者）
- [x] T052 [US3] 建立工具列表組件 frontend/src/components/gallery/ToolList.vue（卡片網格佈局）
- [x] T053 [US3] 實作點擊追蹤邏輯 frontend/src/components/tools/ToolCard.vue（呼叫 API 後開新分頁）
- [x] T054 [US3] 實作分頁組件 frontend/src/components/common/Pagination.vue
- [x] T055 [US3] 實作載入狀態和空狀態 UI

**檢查點**：此時，使用者故事 1、2 和 3 都應該獨立運作

---

## Phase 6: User Story 4 - 依熱門程度排序工具（優先順序：P4）

**目標**：使用者可以依總點擊次數或月點擊次數排序畫廊，前 5 名顯示特殊徽章

**獨立測試**：選擇不同排序選項、驗證工具重新排序、確認前 5 名徽章正確顯示

### 後端實作

- [x] T056 [US4] 擴展工具列表 API 支援排序 backend/src/api/tools.py（sort_by、order 參數）
- [x] T057 [US4] 實作排序查詢邏輯 backend/src/services/tool_service.py（依點擊次數排序、次要排序依上傳日期）
- [x] T058 [US4] 實作前 5 名排名計算 backend/src/services/tool_service.py（在回應中加入 rank 欄位）

### 前端實作

- [x] T059 [P] [US4] 建立排序控制組件 frontend/src/components/gallery/SortControls.vue（下拉選單：總點擊、月點擊、最新）
- [x] T060 [US4] 建立排名徽章組件 frontend/src/components/tools/RankBadge.vue（第 1-5 名特殊圖示）
- [x] T061 [US4] 整合排序控制到畫廊頁面 frontend/src/pages/GalleryPage.vue
- [x] T062 [US4] 更新工具卡片顯示排名徽章 frontend/src/components/tools/ToolCard.vue

**檢查點**：所有使用者故事現在都應該獨立運作

---

## Phase 7: Polish & Cross-Cutting Concerns（收尾階段）

**目的**：影響多個使用者故事的改進

- [x] T063 [P] 建立 API 文件頁面整合 backend/src/main.py（FastAPI Swagger UI 配置）
- [x] T064 [P] 實作 CORS 配置 backend/src/main.py（允許前端 origin）
- [x] T065 [P] 建立健康檢查端點 backend/src/api/health.py（GET /health）
- [x] T066 [P] 添加繁體中文錯誤訊息 backend/src/core/exceptions.py
- [x] T067 [P] 建立使用者個人工具頁面 frontend/src/pages/MyToolsPage.vue
- [x] T068 [P] 實作響應式設計樣式 frontend/src/styles/
- [x] T069 程式碼清理和重構（移除未使用的 import、統一程式碼風格）
- [x] T070 執行 quickstart.md 驗證（確保開發環境設置指南正確）

---

## Phase 8: 按讚功能（新增功能）

**目標**：使用者可以對喜歡的工具按讚，每個使用者對每個工具只能按讚一次，可以取消按讚

**獨立測試**：登入後對工具按讚、確認按讚數增加、再次點擊取消按讚、確認按讚數減少

### 後端實作

- [x] T071 [P] 建立按讚 Pydantic schemas backend/src/schemas/like.py（LikeResponse、LikeStatusResponse）
- [x] T072 實作按讚服務 backend/src/services/like_service.py（toggle_like、get_like_status、check_user_liked）
- [x] T073 實作按讚 API 端點 backend/src/api/tools.py（POST /tools/{id}/like、GET /tools/{id}/like）
- [x] T074 更新工具列表 API 回應，加入 total_likes 和 user_liked 欄位

### 前端實作

- [x] T075 [P] 更新工具 Store frontend/src/stores/tools.ts（加入按讚狀態和操作）
- [x] T076 建立按讚按鈕組件 frontend/src/components/tools/LikeButton.vue
- [x] T077 更新工具卡片組件 frontend/src/components/tools/ToolCard.vue（顯示按讚按鈕和按讚數）
- [x] T078 更新排序控制組件 frontend/src/components/gallery/SortControls.vue（新增依按讚數排序選項）

**檢查點**：按讚功能完整運作

---

## 依賴關係與執行順序

### 階段依賴

- **Setup（Phase 1）**：無依賴 — 可立即開始
- **Foundational（Phase 2）**：依賴 Setup 完成 — **阻擋所有使用者故事**
- **User Stories（Phase 3-6）**：全部依賴 Foundational 完成
  - 使用者故事可平行進行（如有人力）
  - 或按優先順序依序進行（P1 → P2 → P3 → P4）
- **Polish（Phase 7）**：依賴所有預期的使用者故事完成

### 使用者故事依賴

- **US1（P1）**：Foundational 完成後可開始 — 無其他故事依賴
- **US2（P2）**：依賴 US1（需要身份驗證）— 可獨立測試
- **US3（P3）**：依賴 US2（需要有工具可瀏覽）— 可獨立測試
- **US4（P4）**：依賴 US3（需要點擊追蹤）— 可獨立測試

### 各使用者故事內部

- 後端模型 → 服務 → API 端點
- 前端 Store → 頁面 → 組件
- 核心實作 → 整合 → 收尾

### 平行機會

- 所有標記 [P] 的 Setup 任務可平行執行
- 所有標記 [P] 的 Foundational 任務可平行執行（在 Phase 2 內）
- Foundational 完成後，不同使用者故事可由不同開發者平行進行
- 同一故事內標記 [P] 的任務可平行執行

---

## 平行範例：Phase 2 Foundational

```bash
# 可同時啟動的後端任務：
T010: 實作設定管理 backend/src/core/config.py
T011: 實作資料庫連線 backend/src/core/database.py
T012: 實作安全工具 backend/src/core/security.py
T014: 實作錯誤回應格式 backend/src/core/exceptions.py

# 可同時啟動的前端任務：
T017: 配置 Vue Router frontend/src/router/index.ts
T018: 建立 Axios API 客戶端 frontend/src/services/api.ts
T019: 建立共用 UI 組件 frontend/src/components/common/
```

---

## 平行範例：User Story 1

```bash
# 可同時啟動的後端任務：
T025: 建立身份驗證 schemas backend/src/schemas/auth.py

# 可同時啟動的前端任務：
T029: 建立身份驗證 Store frontend/src/stores/auth.ts
T030: 建立登入頁面 frontend/src/pages/LoginPage.vue
T031: 建立註冊頁面 frontend/src/pages/RegisterPage.vue
```

---

## 實作策略

### MVP 優先（僅 User Story 1）

1. 完成 Phase 1: Setup
2. 完成 Phase 2: Foundational（**關鍵** — 阻擋所有故事）
3. 完成 Phase 3: User Story 1
4. **暫停並驗證**：獨立測試 User Story 1
5. 準備好後部署/展示

### 增量交付

1. 完成 Setup + Foundational → 基礎就緒
2. 加入 User Story 1 → 獨立測試 → 部署/展示（MVP！）
3. 加入 User Story 2 → 獨立測試 → 部署/展示
4. 加入 User Story 3 → 獨立測試 → 部署/展示
5. 加入 User Story 4 → 獨立測試 → 部署/展示
6. 每個故事都增加價值，不破壞先前的故事

### 平行團隊策略

多個開發者時：

1. 團隊一起完成 Setup + Foundational
2. Foundational 完成後：
   - 開發者 A：User Story 1（後端）+ User Story 1（前端）
   - 開發者 B：等待 US1 完成後開始 User Story 2
   - 或：一人專注後端，一人專注前端
3. 故事獨立完成並整合

---

## 備註

- [P] 任務 = 不同檔案、無依賴
- [Story] 標籤將任務對應到特定使用者故事以便追蹤
- 每個使用者故事應可獨立完成和測試
- 每個任務或邏輯群組後提交
- 在任何檢查點暫停以獨立驗證故事
- 避免：模糊的任務、同檔案衝突、破壞獨立性的跨故事依賴
