# 資料模型：網頁工具分享平台

**日期**：2026-01-05  
**功能分支**：`001-web-tool-sharing`  
**資料庫**：MariaDB 10.11+  
**ORM**：SQLAlchemy 2.0

---

## 實體關係圖

```text
┌─────────────────┐       ┌─────────────────────┐       ┌─────────────────┐
│      User       │       │      WebTool        │       │   ClickEvent    │
├─────────────────┤       ├─────────────────────┤       ├─────────────────┤
│ id (PK)         │──┐    │ id (PK)             │──┐    │ id (PK)         │
│ username        │  │    │ url                 │  │    │ tool_id (FK)    │
│ password_hash   │  │    │ name                │  │    │ user_id (FK)    │
│ created_at      │  └───<│ uploader_id (FK)    │  └───<│ ip_address      │
│                 │       │ description         │       │ clicked_at      │
│                 │       │ total_clicks        │       └─────────────────┘
│                 │       │ monthly_clicks      │
│                 │       │ total_likes         │       ┌─────────────────┐
│                 │       │ created_at          │       │   LikeEvent     │
│                 │       │ updated_at          │       ├─────────────────┤
│                 │       │                     │──────<│ id (PK)         │
│                 │       │                     │       │ tool_id (FK)    │
└─────────────────┘       └─────────────────────┘       │ user_id (FK)    │
        │                                               │ liked_at        │
        │                                               └─────────────────┘
        │                                                       │
        └───────────────────────────────────────────────────────┘

關係:
User (1) ──────< (N) WebTool      一個使用者可上傳多個工具
WebTool (1) ────< (N) ClickEvent  一個工具可有多個點擊事件
User (1) ────────< (N) ClickEvent 一個使用者可產生多個點擊事件（可選）
WebTool (1) ────< (N) LikeEvent   一個工具可有多個按讚事件
User (1) ────────< (N) LikeEvent  一個使用者可按讚多個工具（每工具限一次）
```

---

## 實體定義

### User（使用者）

代表已註冊的平台使用者。

| 欄位 | 類型 | 限制 | 描述 |
|------|------|------|------|
| `id` | INT | PK, AUTO_INCREMENT | 使用者唯一識別碼 |
| `username` | VARCHAR(50) | UNIQUE, NOT NULL | 使用者帳號 |
| `password_hash` | VARCHAR(255) | NOT NULL | bcrypt 雜湊密碼 |
| `created_at` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 註冊時間 |

**索引**：
- `PRIMARY KEY (id)`
- `UNIQUE INDEX idx_user_username (username)`

**驗證規則**：
- `username`：3-50 字元，僅允許英數字和底線
- `password`（輸入）：至少 8 字元，須包含大小寫字母和數字

**SQLAlchemy 模型**：

```python
class User(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )
    
    # 關係
    tools: Mapped[list["WebTool"]] = relationship(
        back_populates="uploader", lazy="selectin"
    )
```

---

### WebTool（網頁工具）

代表使用者上傳的網頁工具。

| 欄位 | 類型 | 限制 | 描述 |
|------|------|------|------|
| `id` | INT | PK, AUTO_INCREMENT | 工具唯一識別碼 |
| `url` | VARCHAR(2048) | UNIQUE, NOT NULL | 工具網址 |
| `name` | VARCHAR(50) | NOT NULL | 工具名稱 |
| `description` | VARCHAR(500) | NOT NULL | 工具描述 |
| `uploader_id` | INT | FK → users.id, NOT NULL | 上傳者參照 |
| `total_clicks` | INT | NOT NULL, DEFAULT 0 | 總點擊次數 |
| `monthly_clicks` | INT | NOT NULL, DEFAULT 0 | 當月點擊次數 |
| `total_likes` | INT | NOT NULL, DEFAULT 0 | 總按讚數 |
| `created_at` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 上傳時間 |
| `updated_at` | DATETIME | NOT NULL, ON UPDATE CURRENT_TIMESTAMP | 最後更新時間 |

**索引**：
- `PRIMARY KEY (id)`
- `UNIQUE INDEX idx_tool_url (url(255))` — URL 前 255 字元索引
- `INDEX idx_tool_uploader (uploader_id)`
- `INDEX idx_tool_total_clicks (total_clicks DESC)`
- `INDEX idx_tool_monthly_clicks (monthly_clicks DESC)`
- `INDEX idx_tool_total_likes (total_likes DESC)`
- `INDEX idx_tool_created (created_at DESC)`

**驗證規則**：
- `url`：必須為有效 URL 格式（http/https），最多 2048 字元
- `name`：1-50 字元
- `description`：1-500 字元
- `total_clicks`：≥ 0
- `monthly_clicks`：≥ 0

**SQLAlchemy 模型**：

```python
class WebTool(Base):
    __tablename__ = "web_tools"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(String(2048), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    uploader_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )
    total_clicks: Mapped[int] = mapped_column(default=0, nullable=False)
    monthly_clicks: Mapped[int] = mapped_column(default=0, nullable=False)
    total_likes: Mapped[int] = mapped_column(default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now(), nullable=False
    )
    
    # 關係
    uploader: Mapped["User"] = relationship(back_populates="tools")
    click_events: Mapped[list["ClickEvent"]] = relationship(
        back_populates="tool", lazy="selectin"
    )
    like_events: Mapped[list["LikeEvent"]] = relationship(
        back_populates="tool", lazy="selectin"
    )
```

---

### ClickEvent（點擊事件）

記錄每次工具點擊，用於速率限制和分析。

| 欄位 | 類型 | 限制 | 描述 |
|------|------|------|------|
| `id` | INT | PK, AUTO_INCREMENT | 事件唯一識別碼 |
| `tool_id` | INT | FK → web_tools.id, NOT NULL | 被點擊的工具 |
| `user_id` | INT | FK → users.id, NULL | 點擊者（如已登入） |
| `ip_address` | VARCHAR(45) | NOT NULL | 點擊者 IP（支援 IPv6） |
| `clicked_at` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 點擊時間 |

**索引**：
- `PRIMARY KEY (id)`
- `INDEX idx_click_tool (tool_id)`
- `INDEX idx_click_time (clicked_at)`
- ~~`INDEX idx_click_rate_limit (tool_id, ip_address, clicked_at)`~~ — *已移除（2026-01-06）：原用於速率限制查詢*

**註**：速率限制索引已移除，因為不再檢查點擊速率。保留其他索引用於分析和查詢優化。

**SQLAlchemy 模型**：

```python
class ClickEvent(Base):
    __tablename__ = "click_events"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    tool_id: Mapped[int] = mapped_column(
        ForeignKey("web_tools.id"), nullable=False
    )
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )
    ip_address: Mapped[str] = mapped_column(String(45), nullable=False)
    clicked_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )
    
    # 關係
    tool: Mapped["WebTool"] = relationship(back_populates="click_events")
```

---

### LikeEvent（按讚事件）

記錄使用者對工具的按讚，每個使用者對每個工具只能按讚一次。

| 欄位 | 類型 | 限制 | 描述 |
|------|------|------|------|
| `id` | INT | PK, AUTO_INCREMENT | 事件唯一識別碼 |
| `tool_id` | INT | FK → web_tools.id, NOT NULL | 被按讚的工具 |
| `user_id` | INT | FK → users.id, NOT NULL | 按讚者（必須登入） |
| `liked_at` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 按讚時間 |

**索引**：
- `PRIMARY KEY (id)`
- `UNIQUE INDEX uq_like_tool_user (tool_id, user_id)` — 確保每個使用者對每個工具只能按讚一次
- `INDEX idx_like_tool (tool_id)`
- `INDEX idx_like_user (user_id)`
- `INDEX idx_like_created (liked_at DESC)`

**SQLAlchemy 模型**：

```python
class LikeEvent(Base):
    __tablename__ = "like_events"

    __table_args__ = (
        UniqueConstraint("tool_id", "user_id", name="uq_like_tool_user"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    tool_id: Mapped[int] = mapped_column(
        ForeignKey("web_tools.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    liked_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )

    # 關係
    tool: Mapped["WebTool"] = relationship(back_populates="like_events")
    user: Mapped["User"] = relationship(back_populates="like_events")
```

---

## 狀態轉換

### WebTool 生命週期

```text
┌──────────┐     上傳      ┌──────────┐     點擊      ┌──────────┐
│  不存在   │ ──────────> │   活躍    │ ──────────> │   活躍    │
└──────────┘              └──────────┘              └──────────┘
                               │                         │
                               │      月度重置           │
                               └─────────────────────────┘
                               (monthly_clicks = 0)
```

### 點擊計數邏輯

**更新日期**：2026-01-06（已移除速率限制）

```text
新點擊請求
    │
    ▼
檢查工具是否存在
    │
    ├─ 否 → 返回 404 錯誤
    │
    └─ 是 → 記錄點擊事件
            │
            ├─ 新增 ClickEvent 記錄
            ├─ total_clicks += 1
            └─ monthly_clicks += 1
                    │
                    ▼
              重導向至工具 URL

註：2026-01-06 修改
- 移除速率限制檢查（原：同一 IP/使用者每小時限一次）
- 每次點擊都計算，計算總人次而非唯一使用者數
- 所有點擊事件仍完整記錄在 click_events 表中
```

---

## SQL 遷移腳本

### 初始遷移

```sql
-- 建立 users 表
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 建立 web_tools 表
CREATE TABLE web_tools (
    id INT AUTO_INCREMENT PRIMARY KEY,
    url VARCHAR(2048) NOT NULL,
    name VARCHAR(50) NOT NULL,
    description VARCHAR(500) NOT NULL,
    uploader_id INT NOT NULL,
    total_clicks INT NOT NULL DEFAULT 0,
    monthly_clicks INT NOT NULL DEFAULT 0,
    total_likes INT NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE INDEX idx_tool_url (url(255)),
    INDEX idx_tool_uploader (uploader_id),
    INDEX idx_tool_total_clicks (total_clicks DESC),
    INDEX idx_tool_monthly_clicks (monthly_clicks DESC),
    INDEX idx_tool_total_likes (total_likes DESC),
    INDEX idx_tool_created (created_at DESC),
    CONSTRAINT fk_tool_uploader FOREIGN KEY (uploader_id) 
        REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 建立 click_events 表
CREATE TABLE click_events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tool_id INT NOT NULL,
    user_id INT NULL,
    ip_address VARCHAR(45) NOT NULL,
    clicked_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_click_tool (tool_id),
    INDEX idx_click_time (clicked_at),
    -- 註：idx_click_rate_limit 已移除（2026-01-06），因為不再使用速率限制
    CONSTRAINT fk_click_tool FOREIGN KEY (tool_id) 
        REFERENCES web_tools(id) ON DELETE CASCADE,
    CONSTRAINT fk_click_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 建立 like_events 表
CREATE TABLE like_events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tool_id INT NOT NULL,
    user_id INT NOT NULL,
    liked_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_like_tool (tool_id),
    INDEX idx_like_user (user_id),
    INDEX idx_like_created (liked_at DESC),
    UNIQUE INDEX uq_like_tool_user (tool_id, user_id),
    CONSTRAINT fk_like_tool FOREIGN KEY (tool_id)
        REFERENCES web_tools(id) ON DELETE CASCADE,
    CONSTRAINT fk_like_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### 月度重置事件（MariaDB Event Scheduler）

```sql
-- 啟用事件排程器
SET GLOBAL event_scheduler = ON;

-- 建立月度重置事件
CREATE EVENT IF NOT EXISTS reset_monthly_clicks
ON SCHEDULE EVERY 1 MONTH
STARTS '2026-02-01 00:00:00'  -- 台北時間午夜（伺服器時區設為 UTC+8）
DO
    UPDATE web_tools SET monthly_clicks = 0;
```

---

## Pydantic Schemas

### 請求 Schemas

```python
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, pattern=r'^[a-zA-Z0-9_]+$')
    password: str = Field(..., min_length=8)
    
    @field_validator('password')
    @classmethod
    def password_complexity(cls, v: str) -> str:
        if not re.search(r'[a-z]', v):
            raise ValueError('密碼必須包含小寫字母')
        if not re.search(r'[A-Z]', v):
            raise ValueError('密碼必須包含大寫字母')
        if not re.search(r'\d', v):
            raise ValueError('密碼必須包含數字')
        return v


class UserLogin(BaseModel):
    username: str
    password: str


class ToolCreate(BaseModel):
    url: HttpUrl = Field(..., max_length=2048)
    name: str = Field(..., min_length=1, max_length=50)
    description: str = Field(..., min_length=1, max_length=500)
```

### 回應 Schemas

```python
class UserResponse(BaseModel):
    id: int
    username: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ToolResponse(BaseModel):
    id: int
    url: str
    name: str
    description: str
    uploader_username: str
    total_clicks: int
    monthly_clicks: int
    total_likes: int
    user_liked: bool = False  # 當前使用者是否已按讚
    created_at: datetime
    rank: int | None = None  # 僅在排序時包含

    model_config = ConfigDict(from_attributes=True)


class LikeResponse(BaseModel):
    success: bool
    message: str
    liked: bool  # 當前是否已按讚
    total_likes: int


class LikeStatusResponse(BaseModel):
    liked: bool  # 當前使用者是否已按讚
    total_likes: int


class PaginatedToolsResponse(BaseModel):
    data: list[ToolResponse]
    pagination: PaginationMeta


class PaginationMeta(BaseModel):
    page: int
    per_page: int
    total_items: int
    total_pages: int
```

---

## 查詢範例

### 取得畫廊（依總點擊排序，分頁）

```python
def get_tools_sorted(
    db: Session,
    sort_by: str = "total_clicks",
    order: str = "desc",
    page: int = 1,
    per_page: int = 20
) -> tuple[list[WebTool], int]:
    query = select(WebTool).join(User)
    
    # 排序
    sort_column = getattr(WebTool, sort_by)
    query = query.order_by(
        sort_column.desc() if order == "desc" else sort_column.asc(),
        WebTool.created_at.desc()  # 次要排序
    )
    
    # 計算總數
    total = db.scalar(select(func.count()).select_from(WebTool))
    
    # 分頁
    query = query.offset((page - 1) * per_page).limit(per_page)
    
    return db.scalars(query).all(), total
```

### 記錄點擊（2026-01-06 更新）

```python
def record_click(
    db: Session,
    tool_id: int,
    ip_address: str,
    user_id: int | None
) -> None:
    """記錄點擊事件並更新計數
    
    註：2026-01-06 已移除速率限制，每次點擊都計算
    """
    # 記錄點擊事件
    click_event = ClickEvent(
        tool_id=tool_id,
        user_id=user_id,
        ip_address=ip_address
    )
    db.add(click_event)
    
    # 更新工具點擊計數
    tool = db.get(WebTool, tool_id)
    if tool:
        tool.total_clicks += 1
        tool.monthly_clicks += 1
        db.commit()
```

---

## 資料一致性與索引策略

### 索引使用說明

**查詢優化索引**：
- `idx_tool_total_clicks` - 支援按總點擊排序
- `idx_tool_monthly_clicks` - 支援按月點擊排序
- `idx_tool_created` - 支援按時間排序
- `idx_click_tool` - 支援點擊事件查詢
- `idx_click_time` - 支援時間範圍分析

**已移除的索引**（2026-01-06）：
- ~~`idx_click_rate_limit`~~ - 原用於速率限制檢查，現已不需要

### 資料完整性

- **級聯刪除**：刪除使用者時，其上傳的工具也會刪除（CASCADE）
- **NULL 處理**：刪除使用者時，點擊事件的 user_id 設為 NULL（SET NULL）
- **原子更新**：點擊計數器更新在事務中執行，確保一致性
```
