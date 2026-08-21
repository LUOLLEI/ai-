import client from './client'
import type {
  AnalyzeResult,
  Book,
  ChatMessage,
  ChatSession,
  ErrorPayload,
  ErrorRecord,
  OcrResult,
  ProviderSettings,
  Stat,
} from '@/types'

/* ---------- 错题本 ---------- */
export const fetchBooks = () => client.get<Book[]>('/books').then((r) => r.data)
export const createBook = (name: string, color = '#007AFF') =>
  client.post<Book>('/books', { name, color }).then((r) => r.data)
export const deleteBook = (id: number) => client.delete(`/books/${id}`)

/* ---------- 错题 ---------- */
export const fetchErrors = (params?: {
  book?: number | null
  q?: string
  mastered?: boolean | null
}) =>
  client
    .get<ErrorRecord[]>('/errors', {
      params: {
        book: params?.book ?? undefined,
        q: params?.q || undefined,
        mastered: params?.mastered ?? undefined,
      },
    })
    .then((r) => r.data)

export const createError = (payload: ErrorPayload) =>
  client.post<ErrorRecord>('/errors', payload).then((r) => r.data)

export const updateError = (id: number, payload: Partial<ErrorPayload> & { mastered?: boolean }) =>
  client.patch<ErrorRecord>(`/errors/${id}`, payload).then((r) => r.data)

export const deleteError = (id: number) => client.delete(`/errors/${id}`)

export const reviewError = (id: number) =>
  client.post<ErrorRecord>(`/errors/${id}/review`).then((r) => r.data)

export const analyzeQuestion = (question: string, subject: string) =>
  client
    .post<AnalyzeResult>('/errors/analyze', { question, subject })
    .then((r) => r.data)

export const fetchStats = () => client.get<Stat>('/errors/stats').then((r) => r.data)

/* ---------- AI 答疑 ---------- */
export const fetchSessions = () =>
  client.get<ChatSession[]>('/chat/sessions').then((r) => r.data)

export const createSession = (title = '新对话') =>
  client.post<ChatSession>('/chat/sessions', { title }).then((r) => r.data)

export const fetchMessages = (sessionId: number) =>
  client.get<ChatMessage[]>(`/chat/sessions/${sessionId}/messages`).then((r) => r.data)

export const sendMessage = (sessionId: number, content: string) =>
  client
    .post<ChatMessage>(`/chat/sessions/${sessionId}/messages`, { content })
    .then((r) => r.data)

/* ---------- OCR ---------- */
export const uploadImage = (file: File) => {
  const form = new FormData()
  form.append('file', file)
  return client.post<OcrResult>('/ocr/upload', form).then((r) => r.data)
}

/* ---------- 导出 ---------- */
export const exportPdfUrl = (bookId?: number | null) =>
  `/api/export/pdf${bookId ? `?book=${bookId}` : ''}`

/* ---------- 模型供应商设置 ---------- */
export const getSettings = () =>
  client.get<ProviderSettings>('/api/settings').then((r) => r.data)

export const updateSettings = (payload: {
  model?: string
  base_url?: string
  api_key?: string
}) => client.put<ProviderSettings>('/api/settings', payload).then((r) => r.data)

export const testSettings = () =>
  client.post<{ ok: boolean; message: string }>('/api/settings/test').then((r) => r.data)
