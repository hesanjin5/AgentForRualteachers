import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

export const authApi = {
  login: (data) => api.post('/auth/login', data),
}

export const chatApi = {
  send: (data) => api.post('/chat/', data),
}

export const learningApi = {
  getWeakPoints: (studentId) => api.get('/learning/weak-points', { params: { student_id: studentId } }),
  getProgress: (studentId) => api.get('/learning/progress', { params: { student_id: studentId } }),
  generatePractice: (data) => api.post('/learning/practice', data),
  getWrongQuestions: (studentId) => api.get('/learning/wrong-questions', { params: { student_id: studentId } }),
}

export const profileApi = {
  get: (studentId) => api.get('/profile/', { params: { student_id: studentId } }),
  update: (data) => api.put('/profile/', data),
}

export default api
