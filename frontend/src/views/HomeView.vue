<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { useErrorStore } from '@/stores/errors'
import { useToast } from '@/composables/useToast'
import { exportPdfUrl } from '@/api'
import SideBar from '@/components/layout/SideBar.vue'
import ErrorCard from '@/components/error/ErrorCard.vue'
import ErrorForm from '@/components/error/ErrorForm.vue'
import type { ErrorRecord } from '@/types'

const store = useErrorStore()
const toast = useToast()
const { errors, stats, loading, keyword, masteredFilter } = storeToRefs(store)

const showForm = ref(false)
const editTarget = ref<ErrorRecord | null>(null)
const exporting = ref(false)
const drawerOpen = ref(false) // 移动端分类抽屉

onMounted(() => store.refreshAll())

function openCreate() {
  editTarget.value = null
  showForm.value = true
}

function openEdit(e: ErrorRecord) {
  editTarget.value = e
  showForm.value = true
}

function closeForm() {
  showForm.value = false
  editTarget.value = null
}

async function onExport() {
  exporting.value = true
  try {
    const url = exportPdfUrl(store.currentBookId)
    const resp = await fetch(url)
    if (!resp.ok) throw new Error(`PDF 生成失败（${resp.status}）`)
    const blob = await resp.blob()
    // 从 Content-Disposition 解析中文文件名（RFC5987 filename*）
    const cd = resp.headers.get('Content-Disposition') || ''
    const m = cd.match(/filename\*=UTF-8''([^;]+)/i)
    const fname = m ? decodeURIComponent(m[1]) : 'Recall错题集.pdf'
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = fname
    document.body.appendChild(a)
    a.click()
    a.remove()
    URL.revokeObjectURL(a.href)
    toast.success('PDF 已生成并开始下载')
  } catch (e) {
    toast.error((e as Error).message || '导出失败')
  } finally {
    exporting.value = false
  }
}

async function onStartReview() {
  if (!store.errors.length) {
    toast.info('当前筛选下没有错题')
    return
  }
  await store.doReview(store.errors[0].id)
  toast.success('已开始今日复习，从第一道题开始！')
}

function onSearch() {
  store.loadErrors()
}

function onFilterChange() {
  store.loadErrors()
}
</script>

<template>
  <div>
    <h1 class="text-[28px] font-semibold">我的错题集</h1>
    <p class="text-[13px] text-t2 mb-6">
      AI 已帮你整理 {{ stats?.total ?? 0 }} 道错题，今日待复习 {{ stats?.pending ?? 0 }} 道，加油！
    </p>

    <div class="grid grid-cols-1 md:grid-cols-[240px_1fr] gap-6 items-start">
      <!-- 左侧分类（桌面内联，移动端隐藏改为抽屉） -->
      <div class="hidden md:block">
        <SideBar />
      </div>

      <!-- 右侧内容 -->
      <div>
        <!-- 操作栏 -->
        <div class="flex flex-wrap items-center gap-2.5 mb-5">
          <button class="btn btn-ghost md:hidden" @click="drawerOpen = true">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
              <line x1="3" y1="6" x2="21" y2="6" /><line x1="3" y1="12" x2="21" y2="12" /><line x1="3" y1="18" x2="21" y2="18" />
            </svg>
            分类
          </button>
          <button class="btn btn-ghost" :disabled="exporting" @click="onExport">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><polyline points="7 10 12 15 17 10" /><line x1="12" y1="15" x2="12" y2="3" />
            </svg>
            导出
          </button>
          <button class="btn btn-secondary" @click="onStartReview">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="10" /><polyline points="12 6 12 12 16 14" />
            </svg>
            开始复习
          </button>
          <button class="btn btn-primary" @click="openCreate">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round">
              <line x1="12" y1="5" x2="12" y2="19" /><line x1="5" y1="12" x2="19" y2="12" />
            </svg>
            录入错题
          </button>

          <div class="ml-auto flex gap-2.5 w-full md:w-auto">
            <input
              v-model="keyword"
              class="input md:w-[200px] flex-1 md:flex-none"
              placeholder="搜索题目 / 知识点…"
              @keyup.enter="onSearch"
            />
            <select v-model="masteredFilter" class="input w-auto" @change="onFilterChange">
              <option value="all">全部状态</option>
              <option value="pending">待复习</option>
              <option value="mastered">已掌握</option>
            </select>
          </div>
        </div>

        <!-- 统计 -->
        <div class="flex flex-wrap gap-x-6 gap-y-2 px-1 mb-5">
          <div class="text-[13px] text-t2 flex items-center gap-1.5">
            累计收录 <b class="text-xl font-semibold text-t1">{{ stats?.total ?? 0 }}</b> 题
          </div>
          <div class="text-[13px] text-t2 flex items-center gap-1.5">
            待复习 <b class="text-xl font-semibold text-t1">{{ stats?.pending ?? 0 }}</b> 题
          </div>
          <div class="text-[13px] text-t2 flex items-center gap-1.5">
            已掌握 <b class="text-xl font-semibold text-t1">{{ stats?.mastered ?? 0 }}</b> 题
          </div>
          <div class="text-[13px] text-t2 flex items-center gap-1.5">
            掌握率 <b class="text-xl font-semibold text-t1">{{ stats?.mastery_rate ?? 0 }}%</b>
          </div>
        </div>

        <!-- 卡片网格 -->
        <div v-if="loading" class="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div v-for="i in 4" :key="i" class="card p-4 h-52 animate-pulse bg-page"></div>
        </div>

        <div v-else-if="errors.length" class="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <ErrorCard v-for="e in errors" :key="e.id" :error="e" @edit="openEdit" />
        </div>

        <div v-else class="card p-12 text-center text-t3 text-sm">
          没有找到匹配的错题，换个关键词，或点击「录入错题」添加第一道～
        </div>
      </div>
    </div>

    <!-- 录入 / 编辑弹窗 -->
    <ErrorForm v-if="showForm" :edit-target="editTarget" @close="closeForm" />

    <!-- 移动端分类抽屉 -->
    <div class="md:hidden">
      <div
        class="fixed inset-0 z-50 transition-opacity duration-300"
        :class="drawerOpen ? 'opacity-100' : 'opacity-0 pointer-events-none'"
      >
        <div class="absolute inset-0 bg-black/40" @click="drawerOpen = false"></div>
        <aside
          class="absolute left-0 top-0 bottom-0 w-[80%] max-w-[300px] bg-surface shadow-2xl p-4 overflow-y-auto transition-transform duration-300"
          :class="drawerOpen ? 'translate-x-0' : '-translate-x-full'"
        >
          <div class="flex items-center justify-between mb-3">
            <span class="font-semibold text-t1">错题分类</span>
            <button class="text-t3 text-xl leading-none px-2" @click="drawerOpen = false">×</button>
          </div>
          <SideBar @select="drawerOpen = false" />
        </aside>
      </div>
    </div>
  </div>
</template>
