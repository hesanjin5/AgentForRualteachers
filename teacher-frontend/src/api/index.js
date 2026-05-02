import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

export const chatApi = {
  sendMessage: (messages, studentId) => api.post('/chat/', { messages, student_id: studentId }),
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

export default api
