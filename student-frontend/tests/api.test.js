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

import { authApi, chatApi, learningApi, profileApi } from '../src/api/index.js'

describe('API模块', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('authApi', () => {
    it('login应发送POST请求到/auth/login', async () => {
      mockPost.mockResolvedValue({ data: { student_id: 1, name: '小明' } })
      await authApi.login({ name: '小明', class_name: '三年一班' })
      expect(mockPost).toHaveBeenCalledWith('/auth/login', { name: '小明', class_name: '三年一班' })
    })
  })

  describe('chatApi', () => {
    it('send应发送POST请求到/chat/', async () => {
      mockPost.mockResolvedValue({ data: { response: '你好！' } })
      const messages = [{ role: 'user', content: '你好' }]
      await chatApi.send({ messages, student_id: 1 })
      expect(mockPost).toHaveBeenCalledWith('/chat/', { messages, student_id: 1 })
    })
  })

  describe('learningApi', () => {
    it('getWeakPoints应发送GET请求到/learning/weak-points', async () => {
      mockGet.mockResolvedValue({ data: { weak_points: {} } })
      await learningApi.getWeakPoints(1)
      expect(mockGet).toHaveBeenCalledWith('/learning/weak-points', { params: { student_id: 1 } })
    })

    it('getProgress应发送GET请求到/learning/progress', async () => {
      mockGet.mockResolvedValue({ data: { mastered: 5, improving: 3, weak: 2 } })
      await learningApi.getProgress(1)
      expect(mockGet).toHaveBeenCalledWith('/learning/progress', { params: { student_id: 1 } })
    })

    it('generatePractice应发送POST请求到/learning/practice', async () => {
      mockPost.mockResolvedValue({ data: { questions: [] } })
      await learningApi.generatePractice({ student_id: 1, subject: '数学' })
      expect(mockPost).toHaveBeenCalledWith('/learning/practice', { student_id: 1, subject: '数学' })
    })

    it('getWrongQuestions应发送GET请求到/learning/wrong-questions', async () => {
      mockGet.mockResolvedValue({ data: { wrong_questions: [] } })
      await learningApi.getWrongQuestions(1)
      expect(mockGet).toHaveBeenCalledWith('/learning/wrong-questions', { params: { student_id: 1 } })
    })
  })

  describe('profileApi', () => {
    it('get应发送GET请求到/profile/', async () => {
      mockGet.mockResolvedValue({ data: { name: '小明' } })
      await profileApi.get(1)
      expect(mockGet).toHaveBeenCalledWith('/profile/', { params: { student_id: 1 } })
    })

    it('update应发送PUT请求到/profile/', async () => {
      mockPut.mockResolvedValue({ data: { success: true } })
      await profileApi.update({ student_id: 1, learning_style: '视觉型' })
      expect(mockPut).toHaveBeenCalledWith('/profile/', { student_id: 1, learning_style: '视觉型' })
    })
  })
})
