// API 客户端封装，统一处理请求与错误
import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 15000,
})

// 响应拦截：统一处理错误提示
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const msg = error.response?.data?.detail || error.message || '请求失败'
    ElMessage.error(msg)
    return Promise.reject(error)
  }
)

// ============================================================
// 分类 API
// ============================================================
export const categoryApi = {
  list: () => api.get('/categories'),
  get: (id) => api.get(`/categories/${id}`),
  create: (data) => api.post('/categories', data),
  remove: (id) => api.delete(`/categories/${id}`),
}

// ============================================================
// 配件 API
// ============================================================
export const componentApi = {
  list: (params) => api.get('/components', { params }),
  get: (id) => api.get(`/components/${id}`),
  create: (data) => api.post('/components', data),
  update: (id, data) => api.put(`/components/${id}`, data),
  remove: (id) => api.delete(`/components/${id}`),
  brands: () => api.get('/components/brands'),
}

// ============================================================
// 装机方案 API
// ============================================================
export const buildApi = {
  list: () => api.get('/builds'),
  get: (id) => api.get(`/builds/${id}`),
  create: (data) => api.post('/builds', data),
  update: (id, data) => api.put(`/builds/${id}`, data),
  remove: (id) => api.delete(`/builds/${id}`),
  check: (componentIds, quantities) =>
    api.post('/builds/check', { component_ids: componentIds, quantities }),
}

export default api
