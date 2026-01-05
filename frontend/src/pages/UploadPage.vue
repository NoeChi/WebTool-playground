<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useToolsStore } from '@/stores/tools'
import ErrorMessage from '@/components/common/ErrorMessage.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import { getErrorMessage } from '@/services/api'
import type { AxiosError } from 'axios'

const router = useRouter()
const toolsStore = useToolsStore()

const url = ref('')
const name = ref('')
const description = ref('')
const error = ref('')
const duplicateToolId = ref<number | null>(null)
const loading = ref(false)
const success = ref(false)

// 驗證
const urlValid = computed(() => {
  if (!url.value) return true
  return /^https?:\/\/.+/.test(url.value)
})

const nameValid = computed(() => {
  return name.value.length <= 50
})

const descriptionValid = computed(() => {
  return description.value.length <= 500
})

const canSubmit = computed(() => {
  return (
    url.value &&
    urlValid.value &&
    name.value &&
    nameValid.value &&
    description.value &&
    descriptionValid.value &&
    !loading.value
  )
})

async function handleSubmit() {
  if (!canSubmit.value) return

  error.value = ''
  duplicateToolId.value = null
  loading.value = true

  try {
    await toolsStore.createTool({
      url: url.value,
      name: name.value,
      description: description.value
    })
    success.value = true
    // 2 秒後重導向到畫廊
    setTimeout(() => {
      router.push('/gallery')
    }, 2000)
  } catch (e: unknown) {
    const axiosError = e as AxiosError<{
      error_code?: string
      details?: { existing_tool_id?: number }
    }>
    const errorData = axiosError.response?.data

    if (errorData?.error_code === 'TOOL_URL_EXISTS') {
      error.value = '此網址已被其他工具使用'
      duplicateToolId.value = errorData.details?.existing_tool_id || null
    } else {
      error.value = getErrorMessage(e)
    }
  } finally {
    loading.value = false
  }
}

function resetForm() {
  url.value = ''
  name.value = ''
  description.value = ''
  error.value = ''
  duplicateToolId.value = null
  success.value = false
}
</script>

<template>
  <div class="upload-page">
    <div class="upload-card">
      <h1 class="title">上傳網頁工具</h1>
      <p class="subtitle">分享您發現的好用網頁工具</p>

      <!-- 成功訊息 -->
      <div v-if="success" class="success-message">
        <span class="icon">✅</span>
        <div>
          <p class="success-title">上傳成功！</p>
          <p class="success-desc">您的工具已成功加入畫廊，正在跳轉...</p>
        </div>
      </div>

      <!-- 錯誤訊息 -->
      <template v-else-if="error">
        <ErrorMessage :message="error" @dismiss="error = ''" dismissible />
        <p v-if="duplicateToolId" class="duplicate-link-wrapper">
          <RouterLink :to="`/gallery?highlight=${duplicateToolId}`" class="duplicate-link">
            查看現有工具
          </RouterLink>
        </p>
      </template>

      <form v-if="!success" class="upload-form" @submit.prevent="handleSubmit">
        <div class="form-group">
          <label for="url">工具網址 *</label>
          <input
            id="url"
            v-model="url"
            type="url"
            placeholder="https://example.com/tool"
            required
          />
          <small v-if="url && !urlValid" class="hint error">
            請輸入有效的網址（須以 http:// 或 https:// 開頭）
          </small>
        </div>

        <div class="form-group">
          <label for="name">工具名稱 *</label>
          <input
            id="name"
            v-model="name"
            type="text"
            placeholder="例如：JSON 格式化工具"
            maxlength="50"
            required
          />
          <small class="hint" :class="{ error: !nameValid }"> {{ name.length }}/50 字元 </small>
        </div>

        <div class="form-group">
          <label for="description">工具描述 *</label>
          <textarea
            id="description"
            v-model="description"
            placeholder="簡單描述這個工具的用途..."
            maxlength="500"
            rows="4"
            required
          ></textarea>
          <small class="hint" :class="{ error: !descriptionValid }">
            {{ description.length }}/500 字元
          </small>
        </div>

        <div class="form-actions">
          <button type="button" class="cancel-btn" @click="resetForm">清除</button>
          <button type="submit" class="submit-btn" :disabled="!canSubmit">
            <LoadingSpinner v-if="loading" size="small" />
            <span v-else>上傳工具</span>
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<style scoped>
.upload-page {
  display: flex;
  justify-content: center;
  padding: 2rem 0;
}

.upload-card {
  background: white;
  padding: 2.5rem;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 600px;
}

.title {
  font-size: 1.75rem;
  font-weight: 600;
  color: var(--dark-color);
  margin-bottom: 0.5rem;
  text-align: center;
}

.subtitle {
  color: var(--secondary-color);
  text-align: center;
  margin-bottom: 2rem;
}

.success-message {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.5rem;
  background-color: #d4edda;
  border: 1px solid var(--success-color);
  border-radius: 8px;
  margin-bottom: 1.5rem;
}

.success-message .icon {
  font-size: 2rem;
}

.success-title {
  font-weight: 600;
  color: #155724;
  margin-bottom: 0.25rem;
}

.success-desc {
  color: #155724;
  font-size: 0.9rem;
}

.duplicate-link-wrapper {
  margin-bottom: 1rem;
}

.duplicate-link {
  color: var(--primary-color);
  text-decoration: underline;
}

.upload-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-group label {
  font-weight: 500;
  color: var(--dark-color);
}

.form-group input,
.form-group textarea {
  padding: 0.75rem 1rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
  font-family: inherit;
  transition: border-color 0.2s;
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: var(--primary-color);
}

.form-group textarea {
  resize: vertical;
  min-height: 100px;
}

.hint {
  font-size: 0.85rem;
  color: var(--secondary-color);
}

.hint.error {
  color: var(--danger-color);
}

.form-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 0.5rem;
}

.cancel-btn {
  background: none;
  border: 1px solid var(--secondary-color);
  color: var(--secondary-color);
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  cursor: pointer;
  font-size: 1rem;
  transition: all 0.2s;
}

.cancel-btn:hover {
  background-color: var(--light-color);
}

.submit-btn {
  background-color: var(--primary-color);
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 120px;
}

.submit-btn:hover:not(:disabled) {
  background-color: #3a7bc8;
}

.submit-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}
</style>
