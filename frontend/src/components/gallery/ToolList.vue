<script setup lang="ts">
import ToolCard from '@/components/tools/ToolCard.vue'
import type { Tool } from '@/stores/tools'

defineProps<{
  tools: Tool[]
  highlightedId?: number
}>()

const emit = defineEmits<{
  click: [tool: Tool]
}>()
</script>

<template>
  <div class="tool-list">
    <ToolCard
      v-for="tool in tools"
      :key="tool.id"
      :tool="tool"
      :highlighted="tool.id === highlightedId"
      @click="emit('click', tool)"
    />
  </div>
</template>

<style scoped>
.tool-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

@media (max-width: 640px) {
  .tool-list {
    grid-template-columns: 1fr;
  }
}
</style>
