<script setup lang="ts">
import { useRoute } from 'vue-router'

const route = useRoute()

const navs = [
  { path: '/', label: '错题集', icon: 'book' },
  { path: '/ai', label: 'AI 答疑', icon: 'chat' },
  { path: '/dashboard', label: '数据看板', icon: 'chart' },
  { path: '/settings', label: '模型设置', icon: 'gear' },
  { path: '/help', label: '帮助', icon: 'help' },
]

const iconMap: Record<string, string> = {
  book: '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
  chat: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
  chart: '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
  gear: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
  help: '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
}
</script>

<template>
  <nav
    class="sticky top-0 z-30 h-14 bg-surface border-b border-line flex items-center gap-4 px-6"
  >
    <router-link to="/" class="flex items-center gap-2.5 shrink-0 font-semibold text-brand text-base">
      <span
        class="w-[30px] h-[30px] rounded-full flex items-center justify-center text-white text-sm font-semibold"
        style="background: linear-gradient(135deg, #007AFF, #5AC8FA)"
      >
        R
      </span>
      Recall
    </router-link>

    <div class="hidden md:flex gap-1 flex-1">
      <router-link
        v-for="n in navs"
        :key="n.path"
        :to="n.path"
        class="flex items-center gap-1.5 text-sm text-t2 hover:bg-page hover:text-t1 px-3.5 py-2 rounded-btn transition-colors"
        :class="{ 'text-brand font-semibold bg-page': route.path === n.path }"
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor"
          stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" v-html="iconMap[n.icon]" />
        {{ n.label }}
      </router-link>
    </div>

    <div class="ml-auto flex items-center gap-3">
      <span class="tagpill hidden sm:inline-flex">
        <span class="w-2 h-2 rounded-full bg-ok"></span>已连续打卡 7 天
      </span>
      <span class="w-[30px] h-[30px] rounded-full bg-brand flex items-center justify-center text-white text-xs font-semibold">罗</span>
    </div>
  </nav>
</template>
