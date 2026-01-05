<script setup lang="ts">
import type { Tool } from '@/stores/tools'

const props = defineProps<{
  tool: Tool
  highlighted?: boolean
}>()

const emit = defineEmits<{
  click: []
}>()

function handleClick() {
  emit('click')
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

// 格式化數字
function formatNumber(num: number): string {
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + '萬'
  }
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'k'
  }
  return num.toString()
}
</script>

<template>
  <article
    class="tool-card"
    :class="{ highlighted: highlighted, 'has-rank': tool.rank && tool.rank <= 5 }"
    @click="handleClick"
  >
    <!-- 排名徽章 -->
    <div v-if="tool.rank && tool.rank <= 5" class="rank-badge" :class="`rank-${tool.rank}`">
      {{ tool.rank }}
    </div>

    <header class="card-header">
      <h3 class="tool-name">{{ tool.name }}</h3>
      <span class="uploader">by {{ tool.uploader.username }}</span>
    </header>

    <p class="tool-description">{{ tool.description }}</p>

    <footer class="card-footer">
      <div class="stats">
        <span class="stat" title="總點擊">
          👆 {{ formatNumber(tool.total_clicks) }}
        </span>
        <span class="stat" title="本月點擊">
          📅 {{ formatNumber(tool.monthly_clicks) }}
        </span>
      </div>
      <time class="created-at" :datetime="tool.created_at">
        {{ formatDate(tool.created_at) }}
      </time>
    </footer>

    <div class="hover-overlay">
      <span class="open-text">點擊開啟 ↗</span>
    </div>
  </article>
</template>

<style scoped>
.tool-card {
  position: relative;
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: all 0.2s;
  overflow: hidden;
}

.tool-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.tool-card.highlighted {
  animation: highlight 1s ease-in-out 2;
  border: 2px solid var(--primary-color);
}

@keyframes highlight {
  0%,
  100% {
    background-color: white;
  }
  50% {
    background-color: #e3f2fd;
  }
}

.tool-card.has-rank {
  border-left: 4px solid var(--warning-color);
}

.rank-badge {
  position: absolute;
  top: -8px;
  right: 16px;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 0.9rem;
  color: white;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.rank-badge.rank-1 {
  background: linear-gradient(135deg, #ffd700, #ffb300);
}

.rank-badge.rank-2 {
  background: linear-gradient(135deg, #c0c0c0, #a0a0a0);
}

.rank-badge.rank-3 {
  background: linear-gradient(135deg, #cd7f32, #b8702c);
}

.rank-badge.rank-4,
.rank-badge.rank-5 {
  background: linear-gradient(135deg, var(--primary-color), #3a7bc8);
}

.card-header {
  margin-bottom: 0.75rem;
}

.tool-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--dark-color);
  margin-bottom: 0.25rem;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.uploader {
  font-size: 0.85rem;
  color: var(--secondary-color);
}

.tool-description {
  font-size: 0.95rem;
  color: var(--dark-color);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-bottom: 1rem;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.85rem;
}

.stats {
  display: flex;
  gap: 1rem;
}

.stat {
  color: var(--secondary-color);
}

.created-at {
  color: var(--secondary-color);
}

.hover-overlay {
  position: absolute;
  inset: 0;
  background: rgba(74, 144, 217, 0.95);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.2s;
}

.tool-card:hover .hover-overlay {
  opacity: 1;
}

.open-text {
  color: white;
  font-size: 1.1rem;
  font-weight: 500;
}
</style>
