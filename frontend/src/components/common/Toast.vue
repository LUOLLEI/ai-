<script setup lang="ts">
import { useToastList } from '@/composables/useToast'

const toasts = useToastList()
</script>

<template>
  <div class="fixed left-1/2 bottom-24 md:bottom-10 -translate-x-1/2 z-[99] flex flex-col items-center gap-2 pointer-events-none">
    <transition-group name="toast">
      <div
        v-for="t in toasts"
        :key="t.id"
        class="text-[13px] px-4 py-2 rounded-full text-white"
        :style="{ background: t.kind === 'error' ? 'rgba(255,59,48,.95)' : 'rgba(29,29,31,.92)' }"
      >
        {{ t.msg }}
      </div>
    </transition-group>
  </div>
</template>

<style scoped>
.toast-enter-active,
.toast-leave-active {
  transition: all 0.25s ease;
}
.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateY(8px);
}
</style>
