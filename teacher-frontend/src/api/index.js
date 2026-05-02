import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

api.interceptors.request.use((config) => {
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message)
    return Promise.reject(error)
  }
)

export const chatApi = {
  sendMessage: (messages, studentId = null) =>
    api.post('/chat/', { messages, student_id: studentId }),
  startConversation: () => api.post('/chat/start'),
  endConversation: () => api.post('/chat/end'),
}

export const studentApi = {
  list: () => api.get('/students/'),
  create: (data) => api.post('/students/', data),
  get: (id) => api.get(`/students/${id}`),
}

export const skillApi = {
  list: () => api.get('/skills/'),
  execute: (name, params) => api.post('/skills/execute', params, { params: { name } }),
}

export const uploadApi = {
  uploadFile: (file, onProgress) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/upload/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: onProgress,
    })
  },
  getStatus: () => api.get('/upload/status'),
}

export default api
