/** 全局类型定义，与后端 Pydantic Schema 对齐。 */

export interface Book {
  id: number
  name: string
  color: string
  error_count: number
  created_at: string
}

export interface ErrorRecord {
  id: number
  book_id: number
  book_name: string
  subject: string
  knowledge_point: string
  question: string
  ai_analysis: string
  review_count: number
  mastered: boolean
  created_at: string
}

export interface ErrorPayload {
  book_id: number
  subject: string
  knowledge_point?: string
  question: string
  ai_analysis?: string
}

export interface AnalyzeResult {
  ai_analysis: string
  knowledge_point: string
  demo: boolean
}

export interface ChatSession {
  id: number
  title: string
  created_at: string
  updated_at: string
}

export interface ChatMessage {
  id: number
  session_id: number
  role: 'user' | 'assistant'
  content: string
  created_at: string
}

export interface OcrResult {
  raw_text: string
  structured: {
    question: string
    subject: string
    knowledge_point: string
    ai_analysis: string
  }
  demo: boolean
}

export interface TrendPoint {
  label: string
  value: number
  cumulative: number
}

export interface Stat {
  total: number
  pending: number
  mastered: number
  mastery_rate: number
  by_subject: { subject: string; count: number }[]
  trend: TrendPoint[]
}

export interface ProviderSettings {
  model: string
  base_url: string
  api_key_masked: string
  configured: boolean
}
