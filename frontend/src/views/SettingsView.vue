<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { getSettings, updateSettings, testSettings } from '@/api'
import { useToast } from '@/composables/useToast'
import type { ProviderSettings } from '@/types'

const toast = useToast()

const model = ref('')
const baseUrl = ref('')
const apiKey = ref('')
const current = ref<ProviderSettings | null>(null)

const saving = ref(false)
const testing = ref(false)
const loading = ref(true)

const presets = [
  { name: '硅基流动', base: 'https://api.siliconflow.cn/v1', model: 'deepseek-ai/DeepSeek-V3' },
  { name: 'DeepSeek 官方', base: 'https://api.deepseek.com', model: 'deepseek-chat' },
]

function applyPreset(p: (typeof presets)[number]) {
  baseUrl.value = p.base
  model.value = p.model
}

onMounted(async () => {
  try {
    const s = await getSettings()
    current.value = s
    model.value = s.model
    baseUrl.value = s.base_url
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    loading.value = false
  }
})

async function onSave() {
  if (!model.value.trim() || !baseUrl.value.trim()) {
    toast.error('模型名称与 Base URL 不能为空')
    return
  }
  saving.value = true
  try {
    const payload: { model: string; base_url: string; api_key?: string } = {
      model: model.value.trim(),
      base_url: baseUrl.value.trim(),
    }
    if (apiKey.value.trim()) payload.api_key = apiKey.value.trim()
    const updated = await updateSettings(payload)
    current.value = updated
    apiKey.value = '' // 清空输入，避免明文残留在前端
    toast.success('设置已保存，AI 功能已即时切换为实时模型')
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    saving.value = false
  }
}

async function onTest() {
  if (!current.value?.configured && !apiKey.value.trim()) {
    toast.error('请先填写并保存 API Key 后再测试')
    return
  }
  testing.value = true
  try {
    const res = await testSettings()
    if (res.ok) toast.success(res.message)
    else toast.error(res.message)
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    testing.value = false
  }
}
</script>

<template>
  <div class="px-5 py-6 md:py-8 pb-24 md:pb-8 max-w-2xl mx-auto">
    <header class="mb-6">
      <h1 class="text-xl font-semibold text-t1">模型供应商设置</h1>
      <p class="text-sm text-t2 mt-1.5 leading-relaxed">
        AI 答疑与错题分析依赖大模型供应商。请填写模型名称、API 地址与密钥，
        保存后立即生效，无需重启服务。
      </p>
    </header>

    <div v-if="loading" class="text-t2 text-sm py-10 text-center">加载中…</div>

    <template v-else>
      <!-- 当前状态 -->
      <div class="bg-surface border border-line rounded-2xl p-5 mb-5">
        <div class="flex items-center justify-between mb-3">
          <span class="text-sm font-medium text-t1">当前配置</span>
          <span
            class="tagpill"
            :class="current?.configured ? 'text-ok' : 'text-t2'"
          >
            <span
              class="w-2 h-2 rounded-full"
              :class="current?.configured ? 'bg-ok' : 'bg-t2'"
            ></span>
            {{ current?.configured ? '已连接' : '未配置（演示模式）' }}
          </span>
        </div>
        <dl class="grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-2.5 text-sm">
          <div>
            <dt class="text-t2">模型名称</dt>
            <dd class="text-t1 mt-0.5 break-all">{{ current?.model || '—' }}</dd>
          </div>
          <div>
            <dt class="text-t2">Base URL</dt>
            <dd class="text-t1 mt-0.5 break-all">{{ current?.base_url || '—' }}</dd>
          </div>
          <div class="sm:col-span-2">
            <dt class="text-t2">API Key</dt>
            <dd class="text-t1 mt-0.5 break-all font-mono">
              {{ current?.api_key_masked || '（未设置）' }}
            </dd>
          </div>
        </dl>
      </div>

      <!-- 供应商预设 -->
      <div class="mb-5">
        <span class="text-xs text-t2">常用供应商（一键填充）</span>
        <div class="flex flex-wrap gap-2 mt-2">
          <button
            v-for="p in presets"
            :key="p.name"
            type="button"
            class="px-3 py-1.5 text-xs rounded-full border border-line text-t1 hover:border-brand hover:text-brand transition-colors"
            @click="applyPreset(p)"
          >
            {{ p.name }}
          </button>
        </div>
      </div>

      <!-- 表单 -->
      <div class="bg-surface border border-line rounded-2xl p-5 space-y-5">
        <div>
          <label class="block text-sm font-medium text-t1 mb-1.5">模型名称</label>
          <input
            v-model="model"
            type="text"
            placeholder="如 deepseek-ai/DeepSeek-V3"
            class="w-full px-3 py-2.5 border border-line rounded-btn bg-surface text-t1 text-sm outline-none focus:border-brand transition-colors placeholder:text-t2/60"
          />
          <p class="text-xs text-t2 mt-1.5">
            不同供应商模型名不同，如硅基流动用 <code>deepseek-ai/DeepSeek-V3</code>，DeepSeek 官方用 <code>deepseek-chat</code>。
          </p>
        </div>

        <div>
          <label class="block text-sm font-medium text-t1 mb-1.5">Base URL</label>
          <input
            v-model="baseUrl"
            type="text"
            placeholder="如 https://api.siliconflow.cn/v1"
            class="w-full px-3 py-2.5 border border-line rounded-btn bg-surface text-t1 text-sm outline-none focus:border-brand transition-colors placeholder:text-t2/60"
          />
          <p class="text-xs text-t2 mt-1.5">
            OpenAI 兼容网关地址，硅基流动为 <code>https://api.siliconflow.cn/v1</code>。
          </p>
        </div>

        <div>
          <label class="block text-sm font-medium text-t1 mb-1.5">API Key</label>
          <input
            v-model="apiKey"
            type="password"
            autocomplete="off"
            placeholder="已配置则留空表示不修改"
            class="w-full px-3 py-2.5 border border-line rounded-btn bg-surface text-t1 text-sm outline-none focus:border-brand transition-colors placeholder:text-t2/60"
          />
          <p class="text-xs text-t2 mt-1.5">
            密钥仅保存在后端 <code>.env</code> 中，不会回传前端明文。留空表示保留原有密钥。
          </p>
        </div>

        <div class="flex flex-wrap gap-3 pt-1">
          <button
            type="button"
            class="inline-flex items-center justify-center gap-1.5 bg-brand text-white text-sm font-medium px-5 py-2.5 rounded-btn hover:opacity-90 disabled:opacity-50"
            :disabled="saving"
            @click="onSave"
          >
            {{ saving ? '保存中…' : '保存设置' }}
          </button>
          <button
            type="button"
            class="inline-flex items-center justify-center gap-1.5 border border-line text-t1 text-sm font-medium px-5 py-2.5 rounded-btn hover:bg-page disabled:opacity-50"
            :disabled="testing"
            @click="onTest"
          >
            {{ testing ? '测试中…' : '测试连接' }}
          </button>
        </div>
      </div>

      <p class="text-xs text-t2 mt-5 leading-relaxed">
        说明：保存后若仍显示「演示模式」，通常是 API Key 无效或额度不足，
        系统会自动降级为演示解析，请通过「测试连接」确认密钥可用性。
      </p>
    </template>
  </div>
</template>
