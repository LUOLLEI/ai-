<script setup lang="ts">
import { defineProps } from 'vue'

defineProps<{ color: string; label: string }>()
</script>

<template>
  <span class="tagpill">
    <span class="w-2 h-2 rounded-full" :style="{ background: color }"></span>
    {{ label }}
  </span>
</template>
