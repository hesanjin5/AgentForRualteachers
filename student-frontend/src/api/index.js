import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

export default {
  auth: {
    login: (data) => api.post('/auth/login', data)
  },
  chat: {
    send: (data) => api.post('/chat/', data)
  },
  learning: {
    getWeakPoints: (studentId) => api.get('/learning/weak-points', { params: { student_id: studentId } }),
    getProgress: (studentId) => api.get('/learning/progress', { params: { student_id: studentId } }),
    generatePractice: (data) => api.post('/learning/practice', data)
  },
  profile: {
    get: (studentId) => api.get('/profile/', { params: { student_id: studentId } }),
    update: (data) => api.put('/profile/', data)
  },
  exams: {
    getWrongQuestions: (studentId) => api.get('/learning/wrong-questions', { params: { student_id: studentId } })
  }
}
