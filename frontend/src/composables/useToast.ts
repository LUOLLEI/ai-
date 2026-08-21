/** 轻提示 composable：模块级共享状态，组件与业务代码均可调用。 */
import { ref } from 'vue'

export type ToastKind = 'success' | 'error' | 'info'
export interface ToastItem {
  id: number
  kind: ToastKind
  msg: string
}

const list = ref<ToastItem[]>([])
let seq = 0

function push(kind: ToastKind, msg: string) {
  const id = ++seq
  list.value.push({ id, kind, msg })
  setTimeout(() => {
    list.value = list.value.filter((t) => t.id !== id)
  }, 2200)
}

export function useToast() {
  return {
    success: (msg: string) => push('success', msg),
    error: (msg: string) => push('error', msg),
    info: (msg: string) => push('info', msg),
  }
}

export function useToastList() {
  return list
}
