<script setup lang="ts">
import { computed } from 'vue'
import { useErrorStore } from '@/stores/errors'
import { useToast } from '@/composables/useToast'
import type { Book } from '@/types'

const store = useErrorStore()
const toast = useToast()
const emit = defineEmits<{ (e: 'select'): void }>()

// 选中态统一从 store.currentBookId 派生，组件可在桌面/抽屉两处复用而不冲突
const isAllActive = computed(() => store.currentBookId === null)
const isActive = (b: Book) => store.currentBookId === b.id

function selectAll() {
  store.setBook(null)
  emit('select')
}

function selectBook(b: Book) {
  store.setBook(b.id)
  emit('select')
}

async function onAddBook() {
  const name = window.prompt('新错题本名称：', '新学科')
  if (!name?.trim()) return
  try {
    await store.addBook(name.trim())
    toast.success(`已创建错题本「${name.trim()}」`)
  } catch (e) {
    toast.error((e as Error).message)
  }
}

const totalCount = () => store.books.reduce((s, b) => s + b.error_count, 0)
</script>

<template>
  <aside class="card p-4 md:sticky md:top-20">
    <div class="text-xs font-semibold text-t3 flex items-center justify-between mb-2">
      错题分类
    </div>

    <button
      class="w-full flex items-center gap-2 px-2.5 py-2 rounded-btn text-sm text-t2 hover:bg-page transition-colors"
      :class="{ 'bg-page text-brand font-semibold': isAllActive }"
      @click="selectAll"
    >
      <span class="w-2 h-2 rounded-full bg-brand"></span>
      全部错题
      <span class="ml-auto text-xs text-t3 rounded-full px-2 py-px bg-page" :class="{ 'text-brand': isAllActive }">
        {{ totalCount() }}
      </span>
    </button>

    <div class="text-xs font-semibold text-t3 mt-3 mb-2">我的错题本</div>
    <div class="space-y-0.5 max-h-[42vh] overflow-y-auto pr-0.5">
      <button
        v-for="b in store.books"
        :key="b.id"
        class="w-full flex items-center gap-2 px-2.5 py-2 rounded-btn text-sm text-t2 hover:bg-page transition-colors"
        :class="{ 'bg-page text-brand font-semibold': isActive(b) }"
        @click="selectBook(b)"
      >
        <span class="w-2 h-2 rounded-full" :style="{ background: b.color }"></span>
        {{ b.name }}
        <span class="ml-auto text-xs text-t3 rounded-full px-2 py-px bg-page" :class="{ 'text-brand': isActive(b) }">
          {{ b.error_count }}
        </span>
      </button>
      <p v-if="!store.books.length" class="text-xs text-t3 px-2.5 py-2">暂无错题本，点击下方新建</p>
    </div>

    <button
      class="w-full flex items-center justify-center gap-1.5 mt-3 py-2 rounded-btn text-[13px] text-brand border border-dashed border-line hover:border-brand hover:bg-page transition-colors"
      @click="onAddBook"
    >
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round">
        <line x1="12" y1="5" x2="12" y2="19" /><line x1="5" y1="12" x2="19" y2="12" />
      </svg>
      新增错题本
    </button>
  </aside>
</template>
