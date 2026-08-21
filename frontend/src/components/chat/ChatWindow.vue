<script setup lang="ts">
import { nextTick, onMounted, ref, watch } from 'vue'
import { useToast } from '@/composables/useToast'
import { fetchMessages, sendMessage } from '@/api'
import ChatBubble from '@/components/chat/ChatBubble.vue'
import type { ChatMessage } from '@/types'

const props = defineProps<{ sessionId: number | null }>()
const emit = defineEmits<{ (e: 'title', title: string): void }>()

const toast = useToast()
const messages = ref<ChatMessage[]>([])
const input = ref('')
const sending = ref(false)
const bodyRef = ref<HTMLElement | null>(null)

async function load() {
  if (!props.sessionId) {
    messages.value = []
    return
  }
  messages.value = await fetchMessages(props.sessionId)
  scrollBottom()
}

async function scrollBottom() {
  await nextTick()
  bodyRef.value?.scrollTo({ top: bodyRef.value.scrollHeight })
}

watch(() => props.sessionId, load, { immediate: true })
onMounted(load)

async function onSend() {
  const text = input.value.trim()
  if (!text || !props.sessionId || sending.value) return
  sending.value = true
  input.value = ''
  const tempId = -Date.now()
  // 乐观插入用户消息：发送成功后保留，避免只显示 AI 回复而看不到自己的提问
  messages.value.push({
    id: tempId,
    session_id: props.sessionId,
    role: 'user',
    content: text,
    created_at: new Date().toISOString(),
  })
  scrollBottom()
  try {
    const reply = await sendMessage(props.sessionId, text)
    messages.value.push(reply)
    if (messages.value.length <= 2) emit('title', text.slice(0, 24))
  } catch (e) {
    toast.error((e as Error).message)
    // 失败也保留用户消息：后端已落库，切换会话即可看到，避免前后端不一致
  } finally {
    sending.value = false
    scrollBottom()
  }
}

function onKey(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    onSend()
  }
}
</script>

<template>
  <div class="card flex flex-col overflow-hidden h-full">
    <!-- 头部 -->
    <div class="flex items-center gap-2.5 px-5 py-3.5 border-b border-line">
      <span
        class="w-9 h-9 rounded-full flex items-center justify-center text-white text-sm font-semibold shrink-0"
        style="background: linear-gradient(135deg, #007AFF, #5AC8FA)"
      >
        AI
      </span>
      <div>
        <div class="text-sm font-semibold leading-tight">Recall AI 答疑助手</div>
        <div class="text-xs text-ok">● 在线 · 平均 3 秒回复</div>
      </div>
      <span v-if="sending" class="ml-auto text-xs text-t3">思考中…</span>
    </div>

    <!-- 消息区 -->
    <div ref="bodyRef" class="flex-1 overflow-y-auto p-5 flex flex-col gap-3.5 min-h-[320px]">
      <div v-if="!messages.length && !sending" class="m-auto text-center text-t3 text-sm">
        <p class="text-2xl mb-2">🤔</p>
        <p>把不会的题丢给我，拍照或打字都行</p>
        <p class="text-xs mt-1">我会结合你错题本里的相似题一起讲</p>
      </div>
      <ChatBubble v-for="m in messages" :key="m.id" :msg="m" />
      <div v-if="sending" class="flex gap-2.5 items-start">
        <span class="w-7 h-7 rounded-full flex items-center justify-center text-[11px] text-white font-semibold shrink-0" style="background: linear-gradient(135deg,#007AFF,#5AC8FA)">AI</span>
        <span class="px-4 py-3 rounded-card bg-page inline-flex gap-1">
          <span class="w-1.5 h-1.5 rounded-full bg-brand animate-bounce"></span>
          <span class="w-1.5 h-1.5 rounded-full bg-brand animate-bounce" style="animation-delay:.15s"></span>
          <span class="w-1.5 h-1.5 rounded-full bg-brand animate-bounce" style="animation-delay:.3s"></span>
        </span>
      </div>
    </div>

    <!-- 输入区 -->
    <div class="px-5 py-3.5 border-t border-line flex gap-2.5 items-center bg-surface">
      <textarea
        v-model="input"
        rows="1"
        class="input flex-1 resize-none rounded-[20px] px-4 py-2.5"
        placeholder="描述你的问题，回车发送…"
        @keydown="onKey"
      ></textarea>
      <button
        class="w-9 h-9 rounded-full bg-brand text-white flex items-center justify-center hover:bg-brand-hover transition-colors shrink-0 disabled:opacity-50"
        :disabled="sending || !input.trim()"
        aria-label="发送"
        @click="onSend"
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <line x1="22" y1="2" x2="11" y2="13" />
          <polygon points="22 2 15 22 11 13 2 9 22 2" />
        </svg>
      </button>
    </div>
  </div>
</template>
