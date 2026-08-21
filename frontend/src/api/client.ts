import axios from 'axios'

/** 统一 axios 实例：/api 前缀 + 错误信息提取 */
const client = axios.create({
  baseURL: '/api',
  timeout: 60000,
})

client.interceptors.response.use(
  (res) => res,
  (err) => {
    // FastAPI 校验错误 detail 可能是数组（422），需提取可读信息
    const detail = err?.response?.data?.detail
    let msg: string
    if (Array.isArray(detail)) {
      msg = detail.map((d: any) => d?.msg ?? String(d)).join('；')
    } else if (typeof detail === 'string') {
      msg = detail
    } else {
      msg = err?.message || '网络异常，请检查后端服务是否启动'
    }
    return Promise.reject(new Error(msg))
  },
)

export default client
