<script setup lang="ts">
import { useErrorStore } from '@/stores/errors'
import { useToast } from '@/composables/useToast'
import TagPill from '@/components/common/TagPill.vue'
import type { ErrorRecord } from '@/types'

const props = defineProps<{ error: ErrorRecord }>()
const emit = defineEmits<{ (e: 'edit', error: ErrorRecord): void }>()

const store = useErrorStore()
const toast = useToast()

async function onReview() {
  try {
    await store.doReview(props.error.id)
    toast.success(props.error.review_count + 1 >= 5 ? '已复习 5 次，标记为掌握 🎉' : '复习 +1，继续加油')
  } catch (e) {
    toast.error((e as Error).message)
  }
}

async function onMastered() {
  try {
    await store.markMastered(props.error.id, !props.error.mastered)
    toast.success(props.error.mastered ? '已取消掌握' : '已标记为掌握')
  } catch (e) {
    toast.error((e as Error).message)
  }
}

async function onDelete() {
  if (!window.confirm('确定删除这道错题吗？')) return
  try {
    await store.removeError(props.error.id)
    toast.info('已删除错题')
  } catch (e) {
    toast.error((e as Error).message)
  }
}
</script>

<template>
  <article class="card p-4 flex flex-col">
    <!-- 题目区 -->
    <div class="text-q text-xs font-semibold mb-1.5 flex items-center gap-1.5">
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor"
        stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
        <polyline points="14 2 14 8 20 8" />
      </svg>
      题目
    </div>
    <p class="text-sm text-t1 mb-2.5">{{ error.question }}</p>

    <!-- AI 解析 -->
    <div class="text-a text-xs font-semibold mb-1 mt-2 flex items-center gap-1.5">
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor"
        stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
        <path d="M12 20h9" /><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z" />
      </svg>
      AI 解析
    </div>
    <div class="text-[13px] text-t2 bg-page rounded-btn p-2.5 flex-1 whitespace-pre-line">
      {{ error.ai_analysis || '（暂无解析）' }}
    </div>

    <!-- 标签 -->
    <div class="flex gap-2 flex-wrap mt-3">
      <TagPill color="#007AFF" :label="error.subject" />
      <TagPill color="#10B981" :label="error.knowledge_point || '未分类'" />
      <TagPill v-if="error.mastered" color="#34C759" label="已掌握" />
    </div>

    <!-- 操作 -->
    <div class="flex gap-2 mt-3 items-center">
      <span class="text-xs text-t3 flex items-center gap-1 mr-auto">
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor"
          stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="10" /><polyline points="12 6 12 12 16 14" />
        </svg>
        复习 {{ error.review_count }} 次
      </span>
      <button class="mini" :class="{ 'border-ok text-ok': error.mastered }" @click="onMastered">
        {{ error.mastered ? '已掌握' : '标记掌握' }}
      </button>
      <button class="mini" @click="onReview">复习</button>
      <button class="mini" @click="emit('edit', error)">编辑</button>
      <button class="mini mini-danger" @click="onDelete">删除</button>
    </div>
  </article>
</template>
