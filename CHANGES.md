# 系統更新記錄 - 2026/01/06

## 功能變更

### 1. 點擊計數邏輯修改
**修改前**：點擊數只計算唯一使用者數（同一使用者/IP每小時只能點擊一次）
**修改後**：計算總點擊人次（同一使用者多次點擊都會累加）

#### 修改檔案：
- `/backend/src/services/click_service.py`
  - 移除 `RATE_LIMIT_HOURS` 常量
  - 移除 `_is_rate_limited()` 方法
  - 更新 `record_click()` 方法，移除速率限制檢查
  - 移除不再需要的 imports：`datetime`, `timedelta`, `and_`, `func`, `RateLimitExceededException`

- `/backend/src/api/tools.py`
  - 更新 API 文檔字串，說明每次點擊都會計算

#### 影響：
- ✅ 更準確反映工具受歡迎程度（真實使用次數）
- ✅ 同一使用者可以多次點擊同一工具，每次都計入總數
- ✅ 仍然會記錄每次點擊事件到 `click_events` 表，包含使用者ID和IP

### 2. 刪除功能確認
**狀態**：已完整實現，無需修改

#### 現有功能：
- **後端 API**：
  - `DELETE /api/v1/tools/{tool_id}` - 刪除工具（僅限上傳者）
  - 實作於 `/backend/src/api/tools.py` 和 `/backend/src/services/tool_service.py`
  - 包含權限檢查（只有上傳者可以刪除）

- **前端 UI**：
  - 在「我的工具」頁面（`MyToolsPage.vue`）中已實現
  - 包含二次確認機制（點擊刪除 → 確認刪除/取消）
  - 刪除後自動更新本地列表
  - Store 中已有 `deleteTool()` 方法

#### 使用方式：
1. 登入後進入「我的工具」頁面
2. 在工具卡片右側點擊「刪除」按鈕
3. 會顯示「確認刪除」和「取消」按鈕
4. 點擊「確認刪除」完成刪除

## 技術細節

### 資料庫結構（無變更）
點擊事件仍然保存在 `click_events` 表中，包含：
- `tool_id`：被點擊的工具
- `user_id`：點擊者（可為 NULL）
- `ip_address`：IP 地址
- `clicked_at`：點擊時間

### API 端點（無新增）
所有必要的 API 端點都已存在：
- `POST /api/v1/tools/{tool_id}/click` - 記錄點擊
- `DELETE /api/v1/tools/{tool_id}` - 刪除工具
- `GET /api/v1/tools/user/me` - 獲取我的工具列表

## 測試建議

### 測試點擊功能
1. 登入後點擊同一工具多次
2. 確認總點擊數和月點擊數都有增加
3. 確認在工具卡片上顯示的數字有更新

### 測試刪除功能
1. 上傳一個測試工具
2. 在「我的工具」頁面找到該工具
3. 點擊刪除按鈕
4. 確認顯示二次確認
5. 確認刪除後工具從列表中消失

## 注意事項

⚠️ **重要**：移除速率限制後，理論上可能存在惡意點擊的風險。建議：
- 監控異常高頻點擊行為
- 考慮在前端加入適當的防抖機制
- 或在未來版本中實施更合理的防濫用機制（如：每分鐘限制而非每小時）

## 部署

修改僅涉及 backend 代碼，需要：
1. 重新啟動 backend 服務
2. 前端無需變更（已有完整刪除功能）

```bash
# 使用 docker-compose
cd /home/tung/Documents/WT
docker-compose restart backend
```
