<script setup lang="ts">
import { computed } from 'vue'
import type { ChatMessage } from '@/types'

const props = defineProps<{ msg: ChatMessage }>()

const isMe = computed(() => props.msg.role === 'user')
const time = computed(() => {
  const d = new Date(props.msg.created_at)
  return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
})

/** 渲染富文本：**加粗**、换行、``` 代码块 */
const rendered = computed(() => {
  const esc = props.msg.content.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
  const bold = esc.replace(/\*\*(.+?)\*\*/g, '<b>$1</b>')
  return bold.replace(/\n/g, '<br/>')
})
</script>

<template>
  <div
    class="flex gap-2.5 items-start max-w-[85%]"
    :class="isMe ? 'self-end flex-row-reverse' : ''"
  >
    <span
      class="w-7 h-7 rounded-full flex items-center justify-center text-[11px] text-white font-semibold shrink-0"
      :style="isMe ? 'background:#AEAEB2' : 'background:linear-gradient(135deg,#007AFF,#5AC8FA)'"
    >
      {{ isMe ? '我' : 'AI' }}
    </span>
    <div
      class="px-3.5 py-2.5 rounded-card text-sm"
      :class="isMe ? 'bg-brand text-white rounded-tr-[4px]' : 'bg-page text-t1 rounded-tl-[4px]'"
    >
      <div class="text-[10px] opacity-70 mb-1">{{ time }}</div>
      <div v-html="rendered" />
    </div>
  </div>
</template>
