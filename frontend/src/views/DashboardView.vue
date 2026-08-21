<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { storeToRefs } from 'pinia'
import { useErrorStore } from '@/stores/errors'

const store = useErrorStore()
const { stats } = storeToRefs(store)

onMounted(() => store.loadStats())

/** 学科分布柱状图（SVG，无阴影纯色极简风） */
const bars = computed(() => {
  const list = stats.value?.by_subject ?? []
  const max = Math.max(1, ...list.map((b) => b.count))
  return list.map((b, i) => ({
    label: b.subject,
    count: b.count,
    h: Math.max(6, Math.round((b.count / max) * 120)),
    color: ['#007AFF', '#AF52DE', '#34C759', '#FF9500', '#32ADE6', '#FF2D55', '#5856D6', '#FFCC00'][i % 8],
  }))
})

/** 掌握率环形图 */
const ring = computed(() => {
  const rate = stats.value?.mastery_rate ?? 0
  const r = 52
  const c = 2 * Math.PI * r
  return { r, c, off: c * (1 - rate / 100) }
})

/** 复习趋势（真实数据，来自后端 stats.trend） */
const trend = computed(() => stats.value?.trend ?? [])

/** 两条线共用同一纵坐标上限，保证折线与圆点对齐 */
const chartMax = computed(() =>
  Math.max(1, ...trend.value.map((t) => t.cumulative), ...trend.value.map((t) => t.value)),
)

/** 把一串数值映射成 SVG 折线 points（统一使用 chartMax 缩放） */
function toPoints(series: number[]) {
  const w = 560
  const h = 140
  const max = chartMax.value
  const step = series.length > 1 ? w / (series.length - 1) : w
  return series
    .map((v, i) => `${i * step},${h - (v / max) * (h - 20) - 10}`)
    .join(' ')
}

const cumulativePoints = computed(() => toPoints(trend.value.map((t) => t.cumulative)))
const masteredPoints = computed(() => toPoints(trend.value.map((t) => t.value)))

const firstLabel = computed(() => trend.value[0]?.label ?? '')
const lastLabel = computed(() => trend.value[trend.value.length - 1]?.label ?? '')
</script>

<template>
  <div>
    <h1 class="text-[28px] font-semibold">数据看板</h1>
    <p class="text-[13px] text-t2 mb-6">掌握薄弱学科与复习趋势，让每一次复习都有数据支撑</p>

    <!-- 指标卡 -->
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
      <div class="card p-5">
        <p class="text-xs text-t3 mb-1">累计收录</p>
        <p class="text-3xl font-semibold">{{ stats?.total ?? 0 }}<span class="text-sm text-t3 ml-1">题</span></p>
      </div>
      <div class="card p-5">
        <p class="text-xs text-t3 mb-1">待复习</p>
        <p class="text-3xl font-semibold text-warn">{{ stats?.pending ?? 0 }}<span class="text-sm text-t3 ml-1">题</span></p>
      </div>
      <div class="card p-5">
        <p class="text-xs text-t3 mb-1">已掌握</p>
        <p class="text-3xl font-semibold text-ok">{{ stats?.mastered ?? 0 }}<span class="text-sm text-t3 ml-1">题</span></p>
      </div>
      <div class="card p-5">
        <p class="text-xs text-t3 mb-1">掌握率</p>
        <p class="text-3xl font-semibold text-brand">{{ stats?.mastery_rate ?? 0 }}<span class="text-sm text-t3 ml-1">%</span></p>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
      <!-- 学科分布 -->
      <div class="card p-6">
        <h3 class="text-base font-semibold mb-4">学科错题分布</h3>
        <div v-if="bars.length" class="flex items-end gap-4 h-[160px] px-2">
          <div v-for="b in bars" :key="b.label" class="flex-1 flex flex-col items-center gap-1.5">
            <span class="text-xs text-t2">{{ b.count }}</span>
            <div class="w-full rounded-t" :style="{ height: `${b.h}px`, background: b.color }"></div>
            <span class="text-xs text-t3">{{ b.label }}</span>
          </div>
        </div>
        <p v-else class="text-sm text-t3 text-center py-10">暂无错题数据，先录入几道吧</p>
      </div>

      <!-- 掌握率环形 -->
      <div class="card p-6 flex flex-col items-center">
        <h3 class="text-base font-semibold self-start mb-4">整体掌握率</h3>
        <svg width="150" height="150" viewBox="0 0 120 120">
          <circle cx="60" cy="60" :r="ring.r" fill="none" stroke="#F5F5F7" stroke-width="12" />
          <circle
            cx="60" cy="60" :r="ring.r" fill="none" stroke="#007AFF" stroke-width="12"
            stroke-linecap="round" :stroke-dasharray="ring.c" :stroke-dashoffset="ring.off"
            transform="rotate(-90 60 60)"
          />
          <text x="60" y="58" text-anchor="middle" class="fill-t1" font-size="22" font-weight="600">
            {{ stats?.mastery_rate ?? 0 }}%
          </text>
          <text x="60" y="76" text-anchor="middle" class="fill-t3" font-size="9">已掌握</text>
        </svg>
        <div class="flex gap-5 mt-3 text-xs text-t2">
          <span class="flex items-center gap-1.5"><span class="w-2 h-2 rounded-full bg-ok"></span>已掌握 {{ stats?.mastered ?? 0 }}</span>
          <span class="flex items-center gap-1.5"><span class="w-2 h-2 rounded-full bg-warn"></span>待复习 {{ stats?.pending ?? 0 }}</span>
        </div>
      </div>

      <!-- 复习趋势 -->
      <div class="card p-6 lg:col-span-2">
        <div class="flex items-center justify-between mb-1">
          <h3 class="text-base font-semibold">近 10 周掌握与收录趋势</h3>
          <div class="flex gap-4 text-xs">
            <span class="flex items-center gap-1.5 text-t2"><span class="w-2.5 h-2.5 rounded-full bg-brand"></span>累计收录</span>
            <span class="flex items-center gap-1.5 text-t2"><span class="w-2.5 h-2.5 rounded-full bg-ok"></span>累计掌握</span>
          </div>
        </div>
        <p class="text-xs text-t3 mb-4">基于真实错题创建时间还原（非演示数据）</p>
        <svg v-if="trend.length" width="100%" height="150" viewBox="0 0 560 150" preserveAspectRatio="none">
          <polyline :points="cumulativePoints" fill="none" stroke="#007AFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />
          <polyline :points="masteredPoints" fill="none" stroke="#34C759" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />
          <circle v-for="(t, i) in trend" :key="'c' + i" :cx="(560 / (trend.length - 1)) * i" :cy="140 - (t.cumulative / chartMax) * 120 - 10" r="3.5" fill="#007AFF" />
          <circle v-for="(t, i) in trend" :key="'m' + i" :cx="(560 / (trend.length - 1)) * i" :cy="140 - (t.value / chartMax) * 120 - 10" r="3.5" fill="#34C759" />
        </svg>
        <p v-else class="text-sm text-t3 text-center py-10">暂无数据，先录入几道错题吧</p>
        <div v-if="trend.length" class="flex justify-between text-xs text-t3 mt-1">
          <span>{{ firstLabel }}</span>
          <span>{{ lastLabel }}</span>
        </div>
      </div>
    </div>
  </div>
</template>
