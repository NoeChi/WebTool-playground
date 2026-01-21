<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  sortBy: string
  order: string
}>()

const emit = defineEmits<{
  change: [sortBy: string, order: string]
}>()

const sortOptions = [
  { value: 'created_at', label: '最新上傳' },
  { value: 'total_clicks', label: '總點擊數' },
  { value: 'monthly_clicks', label: '本月熱門' },
  { value: 'total_likes', label: '最多按讚' }
]

const currentLabel = computed(() => {
  const option = sortOptions.find(o => o.value === props.sortBy)
  return option?.label || '排序'
})

function handleChange(value: string) {
  // 切換排序欄位時，點擊/按讚類排序預設降序
  const newOrder = value.includes('clicks') || value.includes('likes') ? 'desc' : 'desc'
  emit('change', value, newOrder)
}

function toggleOrder() {
  emit('change', props.sortBy, props.order === 'desc' ? 'asc' : 'desc')
}
</script>

<template>
  <div class="sort-controls">
    <div class="sort-buttons">
      <button
        v-for="option in sortOptions"
        :key="option.value"
        class="sort-btn"
        :class="{ active: sortBy === option.value }"
        @click="handleChange(option.value)"
      >
        {{ option.label }}
      </button>
    </div>

    <button class="order-btn" @click="toggleOrder" :title="order === 'desc' ? '降序' : '升序'">
      {{ order === 'desc' ? '↓' : '↑' }}
    </button>
  </div>
</template>

<style scoped>
.sort-controls {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-bottom: 2rem;
  flex-wrap: wrap;
}

.sort-buttons {
  display: flex;
  gap: 0.5rem;
  background: white;
  padding: 0.25rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.sort-btn {
  background: none;
  border: none;
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
  color: var(--secondary-color);
  cursor: pointer;
  border-radius: 6px;
  transition: all 0.2s;
}

.sort-btn:hover {
  background-color: var(--light-color);
}

.sort-btn.active {
  background-color: var(--primary-color);
  color: white;
}

.order-btn {
  background: white;
  border: none;
  width: 36px;
  height: 36px;
  border-radius: 8px;
  font-size: 1.2rem;
  cursor: pointer;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  transition: all 0.2s;
}

.order-btn:hover {
  background-color: var(--light-color);
}
</style>
