# 🚀 網頁工具分享平台 (Web Tool Sharing Platform)

這是一個讓使用者分享、瀏覽和使用各種網頁工具的平台。

## 🛠️ 技術堆疊

- **前端**: Vue 3, TypeScript, Vite, Pinia, Vue Router, Axios
- **後端**: Python 3.11+, FastAPI, SQLAlchemy, Pydantic, Alembic
- **資料庫**: MariaDB 10.11+
- **容器化**: Docker & Docker Compose

## 🚀 快速開始

### 方式一：Docker 一鍵部署 (推薦)

確保已安裝 [Docker](https://www.docker.com/) 和 Docker Compose，然後執行：

```bash
docker compose up -d --build
```

完成後即可訪問：

| 服務 | 網址 |
|------|------|
| 🌐 前端頁面 | http://localhost |
| 📚 後端 API 文件 | http://localhost:8000/docs |
| 🗄️ phpMyAdmin (可選) | http://localhost:8080 |

> 💡 若需要 phpMyAdmin，請使用：`docker compose --profile tools up -d --build`

停止服務：

```bash
docker compose down
```

---

### 方式二：本地開發環境

#### 1. 環境準備

確保您的系統已安裝以下工具：

- [Docker](https://www.docker.com/) & Docker Compose (用於資料庫)
- [Python 3.11+](https://www.python.org/)
- [uv](https://github.com/astral-sh/uv) (Python 套件管理器)
- [Node.js 20+](https://nodejs.org/)

#### 2. 啟動資料庫

使用 Docker Compose 僅啟動 MariaDB 服務：

```bash
docker compose up -d mariadb
```

#### 3. 後端設置 (Backend)

```bash
cd backend

# 建立虛擬環境並安裝依賴
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
uv pip install -r requirements.txt

# 設定環境變數
cp .env.example .env

# 執行資料庫遷移
alembic upgrade head

# 啟動開發伺服器
uvicorn src.main:app --reload --port 8000
```

後端 API 文件：http://localhost:8000/docs

#### 4. 前端設置 (Frontend)

```bash
cd frontend

# 安裝依賴
npm install

# 設定環境變數
cp .env.example .env.local

# 啟動開發伺服器
npm run dev
```

前端頁面：http://localhost:5173

---

## ✨ 功能特色

- **使用者系統**: 註冊、登入 (JWT)、個人工具管理
- **工具畫廊**: 瀏覽所有工具、分頁顯示、熱門排序
- **工具上傳**: 提交新工具網址、自動檢查重複
- **點擊追蹤**: 記錄工具點擊次數、防止重複計數 (Rate Limiting)
- **排名系統**: 根據點擊熱度顯示前 5 名徽章

## 📁 專案結構

```
.
├── backend/            # FastAPI 後端程式碼
│   ├── alembic/        # 資料庫遷移腳本
│   ├── src/            # 原始碼
│   └── ...
├── frontend/           # Vue 3 前端程式碼
│   ├── src/            # 原始碼
│   └── ...
├── specs/              # 專案規格文件
└── docker-compose.yml  # 容器化部署設定 (全端)
```

## 📝 License

MIT License
# WebTool-playground
