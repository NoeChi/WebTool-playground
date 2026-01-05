# 快速啟動指南：網頁工具分享平台

**日期**：2026-01-05  
**功能分支**：`001-web-tool-sharing`

本指南說明如何設置開發環境並執行網頁工具分享平台。

---

## 前置需求

### 系統需求

- **作業系統**：Linux、macOS 或 Windows（WSL2）
- **Git**：2.30+
- **Docker**：24.0+（用於 MariaDB）

### 開發工具

| 工具 | 版本 | 用途 |
|------|------|------|
| Python | 3.11+ | 後端執行環境 |
| Node.js | 20 LTS+ | 前端建置工具 |
| pnpm | 8.0+ | 前端套件管理（推薦）或 npm |

---

## 專案設置

### 1. 複製專案

```bash
git clone <repository-url>
cd wt
git checkout 001-web-tool-sharing
```

### 2. 啟動資料庫

```bash
# 使用 Docker 啟動 MariaDB
docker run -d \
  --name wt-mariadb \
  -e MYSQL_ROOT_PASSWORD=root \
  -e MYSQL_DATABASE=web_tools \
  -e MYSQL_USER=wt_user \
  -e MYSQL_PASSWORD=wt_password \
  -p 3306:3306 \
  mariadb:10.11

# 等待資料庫就緒
docker logs -f wt-mariadb
# 看到 "ready for connections" 後按 Ctrl+C
```

### 3. 設置後端

```bash
cd backend

# 建立虛擬環境
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安裝依賴
pip install -r requirements.txt

# 複製環境變數範本
cp .env.example .env

# 編輯 .env 設定資料庫連線
# DATABASE_URL=mysql+pymysql://wt_user:wt_password@localhost:3306/web_tools
```

### 4. 初始化資料庫

```bash
# 執行資料庫遷移
alembic upgrade head

# （可選）載入測試資料
python scripts/seed_data.py
```

### 5. 設置前端

```bash
cd ../frontend

# 安裝依賴
pnpm install  # 或 npm install

# 複製環境變數範本
cp .env.example .env.local

# 編輯 .env.local 設定 API URL
# VITE_API_BASE_URL=http://localhost:8000/api/v1
```

---

## 開發伺服器

### 啟動後端

```bash
cd backend
source .venv/bin/activate

# 開發模式（熱重載）
uvicorn src.main:app --reload --port 8000

# 後端 API 文件：http://localhost:8000/docs
```

### 啟動前端

```bash
cd frontend

# 開發模式（熱重載）
pnpm dev  # 或 npm run dev

# 前端應用：http://localhost:5173
```

---

## 環境變數

### 後端 (.env)

```bash
# 資料庫
DATABASE_URL=mysql+pymysql://wt_user:wt_password@localhost:3306/web_tools

# JWT 設定
JWT_SECRET_KEY=your-super-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# 時區
TZ=Asia/Taipei

# 開發模式
DEBUG=true
```

### 前端 (.env.local)

```bash
# API 基礎 URL
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

---

## 常用指令

### 後端

```bash
# 執行測試
pytest

# 執行測試（含覆蓋率）
pytest --cov=src --cov-report=html

# 程式碼檢查
ruff check src tests

# 程式碼格式化
ruff format src tests

# 建立新的資料庫遷移
alembic revision --autogenerate -m "描述變更"
```

### 前端

```bash
# 執行測試
pnpm test

# 執行測試（含覆蓋率）
pnpm test:coverage

# 程式碼檢查
pnpm lint

# 程式碼格式化
pnpm format

# 建置生產版本
pnpm build
```

---

## API 端點快速參考

| 方法 | 端點 | 描述 | 需登入 |
|------|------|------|--------|
| POST | `/auth/register` | 註冊新使用者 | ❌ |
| POST | `/auth/login` | 使用者登入 | ❌ |
| POST | `/auth/logout` | 使用者登出 | ✅ |
| POST | `/auth/refresh` | 重新整理 Token | ❌ |
| GET | `/tools` | 取得工具列表 | ❌ |
| POST | `/tools` | 上傳新工具 | ✅ |
| GET | `/tools/{id}` | 取得工具詳情 | ❌ |
| PUT | `/tools/{id}` | 更新工具 | ✅ |
| DELETE | `/tools/{id}` | 刪除工具 | ✅ |
| POST | `/tools/{id}/click` | 記錄點擊 | ❌ |
| GET | `/users/me` | 取得當前使用者 | ✅ |
| GET | `/users/me/tools` | 取得我的工具 | ✅ |

完整 API 文件請參閱：
- [OpenAPI 規格](contracts/openapi.yaml)
- 開發伺服器 Swagger UI：http://localhost:8000/docs

---

## 疑難排解

### 資料庫連線失敗

```bash
# 檢查 MariaDB 容器狀態
docker ps -a | grep wt-mariadb

# 檢查連線
docker exec -it wt-mariadb mysql -u wt_user -p web_tools

# 重啟容器
docker restart wt-mariadb
```

### 前端無法連線後端

1. 確認後端正在執行：`curl http://localhost:8000/docs`
2. 檢查 CORS 設定是否允許前端 origin
3. 確認 `.env.local` 中的 `VITE_API_BASE_URL` 正確

### JWT Token 過期

- Access token 預設 30 分鐘過期
- 前端會自動使用 refresh token 更新
- 如果 refresh token 也過期（7 天），需重新登入

---

## 下一步

1. 閱讀[資料模型文件](data-model.md)了解資料庫結構
2. 閱讀[技術研究報告](research.md)了解架構決策
3. 查看[實作計劃](plan.md)了解專案結構和開發流程
