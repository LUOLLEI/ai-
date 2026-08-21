<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()

const items = [
  {
    icon: '📷',
    title: '拍照录入',
    desc: '打开「录入错题」→ 拍照上传，PaddleOCR 自动识别题目，AI 一键生成解析与知识点。',
  },
  {
    icon: '💬',
    title: 'AI 答疑',
    desc: '不会的题直接问，AI 会结合你错题本里的相似题一起讲，讲完可一键归档。',
  },
  {
    icon: '🔁',
    title: '间隔复习',
    desc: '点击「开始复习」按遗忘曲线安排复习，复习 5 次自动标记为已掌握。',
  },
  {
    icon: '📊',
    title: '数据看板',
    desc: '学科分布、掌握率、复习趋势一目了然，薄弱学科优先补。',
  },
  {
    icon: '📄',
    title: 'PDF 导出',
    desc: '按错题本导出中文 PDF 错题集（ReportLab），考前打印复习。',
  },
]

const faqs = [
  ['没有配置 DeepSeek Key 能用吗？', '能。后端会自动进入演示模式，返回模板解析与回复，全流程可跑通；配置 DEEPSEEK_API_KEY 后即为真实 AI。'],
  ['OCR 识别报错？', 'PaddleOCR-VL 依赖较重，未安装时后端自动降级为演示文本。安装：pip install paddlepaddle paddleocr。'],
  ['数据存在哪里？', 'SQLite 数据库与 ChromaDB 向量库都在 backend/data/ 目录，删除即重置。'],
  ['如何导出 PDF？', '错题集页点击「导出」，按当前筛选的错题本生成并下载。'],
]
</script>

<template>
  <div>
    <h1 class="text-[28px] font-semibold">帮助中心</h1>
    <p class="text-[13px] text-t2 mb-6">快速上手 Recall，有问题随时问 AI 助手</p>

    <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
      <div v-for="it in items" :key="it.title" class="card p-5 flex gap-4">
        <span class="text-2xl shrink-0">{{ it.icon }}</span>
        <div>
          <h3 class="text-sm font-semibold mb-1">{{ it.title }}</h3>
          <p class="text-[13px] text-t2 leading-relaxed">{{ it.desc }}</p>
        </div>
      </div>
    </div>

    <div class="card p-6">
      <h3 class="text-base font-semibold mb-4">常见问题</h3>
      <div v-for="(f, i) in faqs" :key="i" class="py-3 border-b border-line last:border-b-0 last:pb-0 first:pt-0">
        <p class="text-sm font-semibold mb-1">{{ f[0] }}</p>
        <p class="text-[13px] text-t2">{{ f[1] }}</p>
      </div>
      <div class="mt-6 pt-4 border-t border-line flex gap-3">
        <button class="btn btn-secondary" @click="router.push('/ai')">去问 AI 助手</button>
        <button class="btn btn-primary" @click="router.push('/')">返回错题集</button>
      </div>
    </div>
  </div>
</template>
