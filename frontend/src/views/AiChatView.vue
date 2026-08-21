<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useToast } from '@/composables/useToast'
import { createSession, fetchSessions } from '@/api'
import ChatWindow from '@/components/chat/ChatWindow.vue'
import type { ChatSession } from '@/types'

const toast = useToast()
const sessions = ref<ChatSession[]>([])
const activeId = ref<number | null>(null)

function fmt(s: ChatSession) {
  const d = new Date(s.updated_at)
  const today = new Date()
  if (d.toDateString() === today.toDateString()) return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
  return `${d.getMonth() + 1}/${d.getDate()}`
}

function groupTitle(s: ChatSession) {
  const d = new Date(s.updated_at)
  const today = new Date()
  const y = new Date()
  y.setDate(y.getDate() - 1)
  if (d.toDateString() === today.toDateString()) return '今天'
  if (d.toDateString() === y.toDateString()) return '昨天'
  return '更早'
}

const grouped = () => {
  const map: Record<string, ChatSession[]> = {}
  sessions.value.forEach((s) => {
    const k = groupTitle(s)
    ;(map[k] ??= []).push(s)
  })
  return map
}

const groupOrder = ['今天', '昨天', '更早']

async function load() {
  sessions.value = await fetchSessions()
  if (!activeId.value && sessions.value.length) activeId.value = sessions.value[0].id
}

async function onNew() {
  const s = await createSession()
  sessions.value.unshift(s)
  activeId.value = s.id
  toast.success('已开启新对话')
}

function onTitle(t: string) {
  const s = sessions.value.find((x) => x.id === activeId.value)
  if (s && s.title === '新对话') {
    s.title = t
    s.updated_at = new Date().toISOString()
  }
}

onMounted(load)
</script>

<template>
  <div>
    <h1 class="text-[28px] font-semibold">AI 答疑</h1>
    <p class="text-[13px] text-t2 mb-6">拍照 / 打字提问，AI 秒回解题思路，还能自动检索你错题本里的相似题</p>

    <div class="grid grid-cols-1 md:grid-cols-[280px_1fr] gap-6 h-auto md:h-[calc(100vh-240px)] min-h-[520px]">
      <!-- 历史对话 -->
      <aside class="card p-4 flex flex-col overflow-hidden md:max-h-full">
        <button class="btn btn-secondary w-full justify-center mb-3" @click="onNew">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round">
            <line x1="12" y1="5" x2="12" y2="19" /><line x1="5" y1="12" x2="19" y2="12" />
          </svg>
          新对话
        </button>

        <div v-for="g in groupOrder" :key="g" v-show="grouped()[g]?.length">
          <div class="text-xs font-semibold text-t3 mt-2 mb-1.5">{{ g }}</div>
          <button
            v-for="s in grouped()[g]"
            :key="s.id"
            class="w-full flex items-center gap-2 px-2.5 py-2 rounded-btn text-[13px] text-t2 hover:bg-page transition-colors"
            :class="{ 'bg-page text-brand font-semibold': s.id === activeId }"
            @click="activeId = s.id"
          >
            <span
              class="w-[26px] h-[26px] rounded-lg flex items-center justify-center shrink-0"
              :class="s.id === activeId ? 'bg-brand-light text-brand border border-brand' : 'bg-page border border-line text-t2'"
            >
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
              </svg>
            </span>
            <span class="flex-1 truncate">{{ s.title }}</span>
            <span class="text-[11px] text-t3 shrink-0">{{ fmt(s) }}</span>
          </button>
        </div>

        <p v-if="!sessions.length" class="text-xs text-t3 text-center py-6">暂无对话，点击「新对话」开始</p>
      </aside>

      <!-- 聊天窗口 -->
      <ChatWindow :session-id="activeId" @title="onTitle" />
    </div>
  </div>
</template>
