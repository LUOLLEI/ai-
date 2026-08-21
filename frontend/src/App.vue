<script setup lang="ts">
import TopNav from '@/components/layout/TopNav.vue'
import MobileTab from '@/components/layout/MobileTab.vue'
import Toast from '@/components/common/Toast.vue'
</script>

<template>
  <div class="min-h-screen flex flex-col">
    <TopNav />
    <main class="flex-1 w-full max-w-[1120px] mx-auto px-6 pt-8 pb-24 md:px-6 md:pt-8">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
    <MobileTab />
    <Toast />
  </div>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.18s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
