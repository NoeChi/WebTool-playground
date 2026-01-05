<script setup lang="ts">
defineProps<{
  message: string
  type?: 'error' | 'warning' | 'info'
  dismissible?: boolean
}>()

const emit = defineEmits<{
  dismiss: []
}>()

function handleDismiss() {
  emit('dismiss')
}
</script>

<template>
  <div class="error-message" :class="type || 'error'">
    <div class="message-content">
      <span class="icon">
        <template v-if="type === 'warning'">⚠️</template>
        <template v-else-if="type === 'info'">ℹ️</template>
        <template v-else>❌</template>
      </span>
      <span class="text">{{ message }}</span>
    </div>
    <button v-if="dismissible" class="dismiss-btn" @click="handleDismiss" aria-label="關閉">
      ✕
    </button>
  </div>
</template>

<style scoped>
.error-message {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1rem;
}

.error-message.error {
  background-color: #fee2e2;
  border: 1px solid var(--danger-color);
  color: #991b1b;
}

.error-message.warning {
  background-color: #fef3c7;
  border: 1px solid var(--warning-color);
  color: #92400e;
}

.error-message.info {
  background-color: #dbeafe;
  border: 1px solid var(--info-color);
  color: #1e40af;
}

.message-content {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.icon {
  font-size: 1.25rem;
}

.text {
  font-size: 0.95rem;
}

.dismiss-btn {
  background: none;
  border: none;
  font-size: 1rem;
  cursor: pointer;
  padding: 0.25rem;
  opacity: 0.7;
  transition: opacity 0.2s;
}

.dismiss-btn:hover {
  opacity: 1;
}
</style>
