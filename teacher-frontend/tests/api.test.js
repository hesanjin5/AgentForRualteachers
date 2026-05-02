import { describe, it, expect, vi, beforeEach } from 'vitest'

const { mockGet, mockPost } = vi.hoisted(() => ({
  mockGet: vi.fn(),
  mockPost: vi.fn()
}))

vi.mock('axios', () => ({
  default: {
    create: () => ({
      get: mockGet,
      post: mockPost,
      interceptors: {
        request: { use: vi.fn() },
        response: { use: vi.fn() }
      }
    })
  }
}))

import { chatApi, studentApi, skillApi, uploadApi } from '../src/api/index.js'

describe('API模块 - chatApi', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('sendMessage应发送POST请求到/chat/', async () => {
    mockPost.mockResolvedValue({ data: { response: '你好' } })
    const messages = [{ role: 'user', content: '你好' }]
    await chatApi.sendMessage(messages, 1)
    expect(mockPost).toHaveBeenCalledWith('/chat/', { messages, student_id: 1 })
  })

  it('startConversation应发送POST请求到/chat/start', async () => {
    mockPost.mockResolvedValue({ data: {} })
    await chatApi.startConversation()
    expect(mockPost).toHaveBeenCalledWith('/chat/start')
  })

  it('endConversation应发送POST请求到/chat/end', async () => {
    mockPost.mockResolvedValue({ data: {} })
    await chatApi.endConversation()
    expect(mockPost).toHaveBeenCalledWith('/chat/end')
  })
})

describe('API模块 - studentApi', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('list应发送GET请求到/students/', async () => {
    mockGet.mockResolvedValue({ data: [] })
    await studentApi.list()
    expect(mockGet).toHaveBeenCalledWith('/students/')
  })

  it('create应发送POST请求到/students/', async () => {
    mockPost.mockResolvedValue({ data: { id: 1 } })
    await studentApi.create({ name: '小明', grade: '三年级', class_name: '一班' })
    expect(mockPost).toHaveBeenCalledWith('/students/', { name: '小明', grade: '三年级', class_name: '一班' })
  })

  it('get应发送GET请求到/students/:id', async () => {
    mockGet.mockResolvedValue({ data: { id: 1, name: '小明' } })
    await studentApi.get(1)
    expect(mockGet).toHaveBeenCalledWith('/students/1')
  })
})

describe('API模块 - skillApi', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('list应发送GET请求到/skills/', async () => {
    mockGet.mockResolvedValue({ data: [] })
    await skillApi.list()
    expect(mockGet).toHaveBeenCalledWith('/skills/')
  })

  it('execute应发送POST请求到/skills/execute', async () => {
    mockPost.mockResolvedValue({ data: { result: {} } })
    await skillApi.execute('lesson_plan', { subject: '数学' })
    expect(mockPost).toHaveBeenCalledWith('/skills/execute', { subject: '数学' }, { params: { name: 'lesson_plan' } })
  })
})

describe('API模块 - uploadApi', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('getStatus应发送GET请求到/upload/status', async () => {
    mockGet.mockResolvedValue({ data: { status: 'ok' } })
    await uploadApi.getStatus()
    expect(mockGet).toHaveBeenCalledWith('/upload/status')
  })

  it('uploadFile应发送POST请求到/upload/', async () => {
    mockPost.mockResolvedValue({ data: { filename: 'test.txt', status: 'success' } })
    const file = new File(['content'], 'test.txt', { type: 'text/plain' })
    await uploadApi.uploadFile(file)
    expect(mockPost).toHaveBeenCalledWith('/upload/', expect.any(FormData), {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: undefined,
    })
  })
})
