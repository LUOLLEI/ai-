<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useErrorStore } from '@/stores/errors'
import { useToast } from '@/composables/useToast'
import { analyzeQuestion, uploadImage } from '@/api'
import type { ErrorRecord } from '@/types'

const props = defineProps<{
  /** null = 新建；对象 = 编辑 */
  editTarget: ErrorRecord | null
}>()
const emit = defineEmits<{ (e: 'close'): void }>()

const store = useErrorStore()
const toast = useToast()

const bookId = ref<number>(0)
const subject = ref('数学')
const knowledgePoint = ref('')
const question = ref('')
const aiAnalysis = ref('')
const analyzing = ref(false)
const uploading = ref(false)
const ocrDemo = ref(false)

const isEdit = computed(() => !!props.editTarget)

const subjects = ['数学', '物理', '化学', '英语', '生物', '历史', '语文', '地理', '政治']

watch(
  () => props.editTarget,
  (t) => {
    if (t) {
      bookId.value = t.book_id
      subject.value = t.subject
      knowledgePoint.value = t.knowledge_point
      question.value = t.question
      aiAnalysis.value = t.ai_analysis
    } else {
      bookId.value = store.books[0]?.id ?? 0
      subject.value = '数学'
      knowledgePoint.value = ''
      question.value = ''
      aiAnalysis.value = ''
    }
  },
  { immediate: true },
)

watch(
  () => store.books,
  (b) => {
    if (!bookId.value && b.length) bookId.value = b[0].id
  },
  { immediate: true },
)

async function onAnalyze() {
  if (!question.value.trim()) {
    toast.info('请先填写题目')
    return
  }
  analyzing.value = true
  try {
    const r = await analyzeQuestion(question.value, subject.value)
    aiAnalysis.value = r.ai_analysis
    if (r.knowledge_point && !knowledgePoint.value) knowledgePoint.value = r.knowledge_point
    if (r.demo) toast.info('当前为演示解析（未配置 DeepSeek Key）')
    else toast.success('AI 解析完成')
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    analyzing.value = false
  }
}

async function onFileChange(e: Event) {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  uploading.value = true
  try {
    const r = await uploadImage(file)
    ocrDemo.value = r.demo
    question.value = r.structured.question || r.raw_text
    if (r.structured.subject) subject.value = r.structured.subject
    if (r.structured.knowledge_point) knowledgePoint.value = r.structured.knowledge_point
    if (r.structured.ai_analysis) aiAnalysis.value = r.structured.ai_analysis
    toast.success(r.demo ? 'OCR 演示识别完成（未安装 PaddleOCR-VL）' : '拍照识别完成')
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    uploading.value = false
    input.value = ''
  }
}

async function onSubmit() {
  if (!bookId.value) {
    toast.error('请先创建错题本')
    return
  }
  if (!question.value.trim()) {
    toast.info('请填写题目内容')
    return
  }
  try {
    const payload = {
      book_id: bookId.value,
      subject: subject.value,
      knowledge_point: knowledgePoint.value,
      question: question.value,
      ai_analysis: aiAnalysis.value,
    }
    if (isEdit.value && props.editTarget) {
      await store.updateError(props.editTarget.id, payload)
    } else {
      await store.addError(payload)
    }
    toast.success(isEdit.value ? '已保存修改' : '已录入，AI 已同步到知识库')
    emit('close')
  } catch (e) {
    toast.error((e as Error).message)
  }
}
</script>

<template>
  <div class="fixed inset-0 z-50 flex items-center justify-center p-4" style="background: rgba(0,0,0,.28)">
    <div class="card w-full max-w-[640px] max-h-[90vh] overflow-y-auto p-6">
      <div class="flex items-center justify-between mb-5">
        <h3 class="text-xl font-semibold">{{ isEdit ? '编辑错题' : '录入错题' }}</h3>
        <button class="mini" @click="emit('close')">✕ 关闭</button>
      </div>

      <div class="grid grid-cols-2 gap-4 mb-4">
        <label class="block">
          <span class="text-xs text-t2 mb-1.5 block">错题本</span>
          <select v-model="bookId" class="input w-full">
            <option v-for="b in store.books" :key="b.id" :value="b.id">{{ b.name }}</option>
          </select>
        </label>
        <label class="block">
          <span class="text-xs text-t2 mb-1.5 block">学科</span>
          <select v-model="subject" class="input w-full">
            <option v-for="s in subjects" :key="s" :value="s">{{ s }}</option>
          </select>
        </label>
      </div>

      <label class="block mb-4">
        <span class="text-xs text-t2 mb-1.5 block">知识点（可选）</span>
        <input v-model="knowledgePoint" class="input w-full" placeholder="如：函数单调性、牛顿第二定律" />
      </label>

      <label class="block mb-2">
        <span class="text-xs text-t2 mb-1.5 block">题目内容 *</span>
        <textarea v-model="question" rows="3" class="input w-full resize-none" placeholder="粘贴题目，或点击下方按钮拍照录入…"></textarea>
      </label>

      <div class="flex items-center gap-3 mb-4">
        <label class="btn btn-secondary cursor-pointer">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
            <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z" />
            <circle cx="12" cy="13" r="4" />
          </svg>
          {{ uploading ? '识别中…' : '拍照录入' }}
          <input type="file" accept="image/*" class="hidden" @change="onFileChange" />
        </label>
        <button class="btn btn-ghost" :disabled="analyzing" @click="onAnalyze">
          {{ analyzing ? '解析中…' : '✨ AI 生成解析' }}
        </button>
        <span v-if="ocrDemo" class="text-xs text-warn">OCR 演示模式</span>
      </div>

      <label class="block mb-5">
        <span class="text-xs text-t2 mb-1.5 block">AI 解析（可编辑）</span>
        <textarea v-model="aiAnalysis" rows="5" class="input w-full resize-none" placeholder="AI 生成的解析将显示在这里…"></textarea>
      </label>

      <div class="flex justify-end gap-3">
        <button class="btn btn-secondary" @click="emit('close')">取消</button>
        <button class="btn btn-primary" @click="onSubmit">{{ isEdit ? '保存' : '录入错题' }}</button>
      </div>
    </div>
  </div>
</template>
