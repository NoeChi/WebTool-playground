<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useToolsStore, type Tool } from '@/stores/tools'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import ErrorMessage from '@/components/common/ErrorMessage.vue'
import Pagination from '@/components/common/Pagination.vue'

const router = useRouter()
const toolsStore = useToolsStore()

const editingTool = ref<Tool | null>(null)
const editName = ref('')
const editDescription = ref('')
const saving = ref(false)
const deleteConfirmId = ref<number | null>(null)

onMounted(async () => {
  await toolsStore.fetchMyTools()
})

// 開啟編輯模式
function startEdit(tool: Tool) {
  editingTool.value = tool
  editName.value = tool.name
  editDescription.value = tool.description
}

// 取消編輯
function cancelEdit() {
  editingTool.value = null
  editName.value = ''
  editDescription.value = ''
}

// 儲存編輯
async function saveEdit() {
  if (!editingTool.value) return

  saving.value = true
  try {
    await toolsStore.updateTool(editingTool.value.id, {
      name: editName.value,
      description: editDescription.value
    })
    // 更新本地列表
    const tool = toolsStore.myTools.find(t => t.id === editingTool.value!.id)
    if (tool) {
      tool.name = editName.value
      tool.description = editDescription.value
    }
    cancelEdit()
  } catch {
    // 錯誤已由 store 處理
  } finally {
    saving.value = false
  }
}

// 確認刪除
function confirmDelete(toolId: number) {
  deleteConfirmId.value = toolId
}

// 取消刪除
function cancelDelete() {
  deleteConfirmId.value = null
}

// 執行刪除
async function doDelete(toolId: number) {
  try {
    await toolsStore.deleteTool(toolId)
    // 從本地列表移除
    const index = toolsStore.myTools.findIndex(t => t.id === toolId)
    if (index !== -1) {
      toolsStore.myTools.splice(index, 1)
      toolsStore.myToolsTotal -= 1
    }
    deleteConfirmId.value = null
  } catch {
    // 錯誤已由 store 處理
  }
}

// 換頁
async function handlePageChange(page: number) {
  await toolsStore.fetchMyTools({ page })
}

// 前往上傳頁面
function goToUpload() {
  router.push('/upload')
}

// 格式化日期
function formatDate(dateString: string): string {
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-TW', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}
</script>

<template>
  <div class="my-tools-page">
    <header class="page-header">
      <h1>我的工具</h1>
      <button class="upload-btn" @click="goToUpload">+ 上傳工具</button>
    </header>

    <LoadingSpinner v-if="toolsStore.loading" />
    <ErrorMessage v-else-if="toolsStore.error" :message="toolsStore.error" />

    <template v-else>
      <!-- 空狀態 -->
      <div v-if="toolsStore.myTools.length === 0" class="empty-state">
        <p>您還沒有上傳任何工具</p>
        <button class="primary-btn" @click="goToUpload">立即上傳第一個工具</button>
      </div>

      <!-- 工具列表 -->
      <div v-else class="tools-list">
        <div
          v-for="tool in toolsStore.myTools"
          :key="tool.id"
          class="tool-item"
          :class="{ editing: editingTool?.id === tool.id }"
        >
          <!-- 檢視模式 -->
          <template v-if="editingTool?.id !== tool.id">
            <div class="tool-info">
              <h3 class="tool-name">{{ tool.name }}</h3>
              <p class="tool-description">{{ tool.description }}</p>
              <div class="tool-meta">
                <a :href="tool.url" target="_blank" rel="noopener" class="tool-url">
                  {{ tool.url }}
                </a>
                <span class="separator">•</span>
                <span class="stats">👆 {{ tool.total_clicks }} 總點擊</span>
                <span class="separator">•</span>
                <span class="stats">📅 {{ tool.monthly_clicks }} 本月</span>
                <span class="separator">•</span>
                <time class="date">{{ formatDate(tool.created_at) }}</time>
              </div>
            </div>
            <div class="tool-actions">
              <button class="edit-btn" @click="startEdit(tool)">編輯</button>
              <button
                v-if="deleteConfirmId !== tool.id"
                class="delete-btn"
                @click="confirmDelete(tool.id)"
              >
                刪除
              </button>
              <template v-else>
                <button class="confirm-delete-btn" @click="doDelete(tool.id)">確認刪除</button>
                <button class="cancel-btn" @click="cancelDelete">取消</button>
              </template>
            </div>
          </template>

          <!-- 編輯模式 -->
          <template v-else>
            <div class="edit-form">
              <div class="form-group">
                <label>名稱</label>
                <input v-model="editName" type="text" maxlength="50" />
              </div>
              <div class="form-group">
                <label>描述</label>
                <textarea v-model="editDescription" maxlength="500" rows="3"></textarea>
              </div>
              <div class="edit-actions">
                <button class="save-btn" :disabled="saving" @click="saveEdit">
                  {{ saving ? '儲存中...' : '儲存' }}
                </button>
                <button class="cancel-btn" :disabled="saving" @click="cancelEdit">取消</button>
              </div>
            </div>
          </template>
        </div>
      </div>

      <!-- 分頁 -->
      <Pagination
        v-if="toolsStore.myToolsPages > 1"
        :current-page="toolsStore.myToolsPage"
        :total-pages="toolsStore.myToolsPages"
        @change="handlePageChange"
      />
    </template>
  </div>
</template>

<style scoped>
.my-tools-page {
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.page-header h1 {
  font-size: 1.75rem;
  color: var(--dark-color);
}

.upload-btn {
  background-color: var(--primary-color);
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  font-size: 0.95rem;
  cursor: pointer;
  transition: background-color 0.2s;
}

.upload-btn:hover {
  background-color: #3a7bc8;
}

.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.empty-state p {
  color: var(--secondary-color);
  margin-bottom: 1.5rem;
  font-size: 1.1rem;
}

.primary-btn {
  background-color: var(--primary-color);
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
}

.primary-btn:hover {
  background-color: #3a7bc8;
}

.tools-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.tool-item {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: space-between;
  gap: 1rem;
}

.tool-item.editing {
  flex-direction: column;
}

.tool-info {
  flex: 1;
  min-width: 0;
}

.tool-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--dark-color);
  margin-bottom: 0.5rem;
}

.tool-description {
  color: var(--dark-color);
  margin-bottom: 0.75rem;
  line-height: 1.5;
}

.tool-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  align-items: center;
  font-size: 0.85rem;
  color: var(--secondary-color);
}

.tool-url {
  color: var(--primary-color);
  text-decoration: none;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.tool-url:hover {
  text-decoration: underline;
}

.separator {
  color: #ddd;
}

.tool-actions {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  flex-shrink: 0;
}

.edit-btn,
.delete-btn,
.confirm-delete-btn,
.cancel-btn,
.save-btn {
  padding: 0.5rem 1rem;
  border-radius: 6px;
  font-size: 0.9rem;
  cursor: pointer;
  border: none;
  transition: all 0.2s;
}

.edit-btn {
  background-color: var(--light-color);
  color: var(--dark-color);
}

.edit-btn:hover {
  background-color: #e0e0e0;
}

.delete-btn {
  background-color: #fff0f0;
  color: var(--danger-color);
}

.delete-btn:hover {
  background-color: #ffe0e0;
}

.confirm-delete-btn {
  background-color: var(--danger-color);
  color: white;
}

.cancel-btn {
  background-color: var(--light-color);
  color: var(--secondary-color);
}

.edit-form {
  width: 100%;
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  font-weight: 500;
  margin-bottom: 0.5rem;
  color: var(--dark-color);
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: var(--primary-color);
}

.edit-actions {
  display: flex;
  gap: 0.5rem;
  justify-content: flex-end;
}

.save-btn {
  background-color: var(--success-color);
  color: white;
}

.save-btn:hover:not(:disabled) {
  background-color: #1e9e5c;
}

.save-btn:disabled,
.cancel-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 640px) {
  .page-header {
    flex-direction: column;
    gap: 1rem;
    align-items: stretch;
  }

  .tool-item {
    flex-direction: column;
  }

  .tool-actions {
    flex-direction: row;
    justify-content: flex-end;
  }
}
</style>
