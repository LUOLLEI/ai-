import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import * as api from '@/api'
import type { Book, ErrorRecord, Stat } from '@/types'

export const useErrorStore = defineStore('errors', () => {
  const books = ref<Book[]>([])
  const errors = ref<ErrorRecord[]>([])
  const stats = ref<Stat | null>(null)
  const currentBookId = ref<number | null>(null)
  const keyword = ref('')
  const masteredFilter = ref<'all' | 'pending' | 'mastered'>('all')
  const loading = ref(false)

  const currentBook = computed(
    () => books.value.find((b) => b.id === currentBookId.value) ?? null,
  )

  async function loadBooks() {
    books.value = await api.fetchBooks()
  }

  async function loadErrors(opts: { skeleton?: boolean } = {}) {
    const showSkeleton = opts.skeleton ?? false
    if (showSkeleton) loading.value = true
    try {
      const data = await api.fetchErrors({
        book: currentBookId.value,
        q: keyword.value || undefined,
        mastered:
          masteredFilter.value === 'all'
            ? null
            : masteredFilter.value === 'mastered',
      })
      mergeErrors(data)
    } finally {
      if (showSkeleton) loading.value = false
    }
  }

  /** 按 id 原地合并：未变化的错题复用原对象，避免整列重渲染造成的闪烁。 */
  function mergeErrors(incoming: ErrorRecord[]) {
    const prev = new Map(errors.value.map((e) => [e.id, e]))
    errors.value = incoming.map((d) => {
      const old = prev.get(d.id)
      if (old && JSON.stringify(old) === JSON.stringify(d)) return old
      return d
    })
  }

  async function loadStats() {
    stats.value = await api.fetchStats()
  }

  /** skeleton=true 仅首屏/初始加载显示骨架；日常操作使用 false 静默刷新。 */
  async function refreshAll(opts: { skeleton?: boolean } = { skeleton: true }) {
    await Promise.all([
      loadBooks(),
      loadErrors({ skeleton: opts.skeleton }),
      loadStats(),
    ])
  }

  async function addBook(name: string, color = '#007AFF') {
    await api.createBook(name, color)
    await loadBooks()
  }

  async function addError(payload: {
    book_id: number
    subject: string
    knowledge_point?: string
    question: string
    ai_analysis?: string
  }) {
    await api.createError(payload)
    await refreshAll({ skeleton: false })
  }

  async function updateError(
    id: number,
    payload: {
      book_id?: number
      subject?: string
      knowledge_point?: string
      question?: string
      ai_analysis?: string
    },
  ) {
    await api.updateError(id, payload)
    await refreshAll({ skeleton: false })
  }

  async function markMastered(id: number, mastered: boolean) {
    await api.updateError(id, { mastered })
    await refreshAll({ skeleton: false })
  }

  async function doReview(id: number) {
    await api.reviewError(id)
    await refreshAll({ skeleton: false })
  }

  async function removeError(id: number) {
    await api.deleteError(id)
    await refreshAll({ skeleton: false })
  }

  function setBook(id: number | null) {
    currentBookId.value = id
    loadErrors() // 无骨架，分类切换平滑
  }

  return {
    books,
    errors,
    stats,
    currentBookId,
    currentBook,
    keyword,
    masteredFilter,
    loading,
    loadBooks,
    loadErrors,
    loadStats,
    refreshAll,
    addBook,
    addError,
    updateError,
    markMastered,
    doReview,
    removeError,
    setBook,
  }
})
