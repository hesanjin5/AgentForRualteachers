import { describe, it, expect, vi, beforeEach } from 'vitest'

const { mockGet, mockPost, mockPut } = vi.hoisted(() => ({
  mockGet: vi.fn(),
  mockPost: vi.fn(),
  mockPut: vi.fn()
}))

vi.mock('axios', () => ({
  default: {
    create: () => ({
      get: mockGet,
      post: mockPost,
      put: mockPut,
      interceptors: {
        request: { use: vi.fn() },
        response: { use: vi.fn() }
      }
    })
  }
}))

import api from '../src/api/index.js'

describe('API模块', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('auth', () => {
    it('login应发送POST请求到/auth/login', async () => {
      mockPost.mockResolvedValue({ data: { student_id: 1, name: '小明' } })
      await api.auth.login({ name: '小明', class_name: '三年一班' })
      expect(mockPost).toHaveBeenCalledWith('/auth/login', { name: '小明', class_name: '三年一班' })
    })
  })

  describe('chat', () => {
    it('send应发送POST请求到/chat/', async () => {
      mockPost.mockResolvedValue({ data: { response: '你好！' } })
      const messages = [{ role: 'user', content: '你好' }]
      await api.chat.send({ messages, student_id: 1 })
      expect(mockPost).toHaveBeenCalledWith('/chat/', { messages, student_id: 1 })
    })
  })

  describe('learning', () => {
    it('getWeakPoints应发送GET请求到/learning/weak-points', async () => {
      mockGet.mockResolvedValue({ data: { weak_points: {} } })
      await api.learning.getWeakPoints(1)
      expect(mockGet).toHaveBeenCalledWith('/learning/weak-points', { params: { student_id: 1 } })
    })

    it('getProgress应发送GET请求到/learning/progress', async () => {
      mockGet.mockResolvedValue({ data: { mastered: 5, improving: 3, weak: 2 } })
      await api.learning.getProgress(1)
      expect(mockGet).toHaveBeenCalledWith('/learning/progress', { params: { student_id: 1 } })
    })

    it('generatePractice应发送POST请求到/learning/practice', async () => {
      mockPost.mockResolvedValue({ data: { questions: [] } })
      await api.learning.generatePractice({ student_id: 1, subject: '数学' })
      expect(mockPost).toHaveBeenCalledWith('/learning/practice', { student_id: 1, subject: '数学' })
    })
  })

  describe('profile', () => {
    it('get应发送GET请求到/profile/', async () => {
      mockGet.mockResolvedValue({ data: { name: '小明' } })
      await api.profile.get(1)
      expect(mockGet).toHaveBeenCalledWith('/profile/', { params: { student_id: 1 } })
    })

    it('update应发送PUT请求到/profile/', async () => {
      mockPut.mockResolvedValue({ data: { success: true } })
      await api.profile.update({ student_id: 1, learning_style: '视觉型' })
      expect(mockPut).toHaveBeenCalledWith('/profile/', { student_id: 1, learning_style: '视觉型' })
    })
  })

  describe('exams', () => {
    it('getWrongQuestions应发送GET请求到/learning/wrong-questions', async () => {
      mockGet.mockResolvedValue({ data: { wrong_questions: [] } })
      await api.exams.getWrongQuestions(1)
      expect(mockGet).toHaveBeenCalledWith('/learning/wrong-questions', { params: { student_id: 1 } })
    })
  })
})
