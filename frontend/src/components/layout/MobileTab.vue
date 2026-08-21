<script setup lang="ts">
import { useRoute } from 'vue-router'

const route = useRoute()
const tabs = [
  { path: '/', label: '错题集', icon: '📚' },
  { path: '/ai', label: 'AI答疑', icon: '💬' },
  { path: '/dashboard', label: '看板', icon: '📊' },
  { path: '/settings', label: '设置', icon: '⚙️' },
  { path: '/help', label: '帮助', icon: '❓' },
]
</script>

<template>
  <nav
    class="md:hidden fixed bottom-0 left-0 right-0 z-40 bg-surface border-t border-line flex justify-around py-2"
  >
    <router-link
      v-for="t in tabs"
      :key="t.path"
      :to="t.path"
      class="tab-item"
      :class="{ on: route.path === t.path }"
    >
      <span class="text-base leading-none">{{ t.icon }}</span>
      <span>{{ t.label }}</span>
    </router-link>
  </nav>
</template>
