import { describe, it, expect } from 'vitest'
import { createRouter, createMemoryHistory } from 'vue-router'

const createTestRouter = () => {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'Chat', component: { template: '<div>chat</div>' } },
      { path: '/students', name: 'Students', component: { template: '<div>students</div>' } },
      { path: '/analysis', name: 'Analysis', component: { template: '<div>analysis</div>' } },
      { path: '/lesson', name: 'Lesson', component: { template: '<div>lesson</div>' } },
    ]
  })
}

describe('路由配置', () => {
  it('应包含4个路由路径', () => {
    const router = createTestRouter()
    const routes = router.getRoutes()
    const paths = routes.map(r => r.path).filter(p => !p.includes(':'))
    expect(paths).toContain('/')
    expect(paths).toContain('/students')
    expect(paths).toContain('/analysis')
    expect(paths).toContain('/lesson')
  })

  it('根路径应可访问', async () => {
    const router = createTestRouter()
    await router.push('/')
    await router.isReady()
    expect(router.currentRoute.value.path).toBe('/')
  })

  it('学生管理路径应可访问', async () => {
    const router = createTestRouter()
    await router.push('/students')
    await router.isReady()
    expect(router.currentRoute.value.path).toBe('/students')
  })

  it('学情分析路径应可访问', async () => {
    const router = createTestRouter()
    await router.push('/analysis')
    await router.isReady()
    expect(router.currentRoute.value.path).toBe('/analysis')
  })

  it('教案生成路径应可访问', async () => {
    const router = createTestRouter()
    await router.push('/lesson')
    await router.isReady()
    expect(router.currentRoute.value.path).toBe('/lesson')
  })
})
