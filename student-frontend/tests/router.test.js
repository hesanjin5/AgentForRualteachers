import { describe, it, expect } from 'vitest'
import router from '../src/router/index.js'

describe('路由配置', () => {
  it('应包含正确的路由路径', () => {
    const routes = router.getRoutes()
    const paths = routes.map(r => r.path)
    expect(paths).toContain('/login')
    expect(paths).toContain('/chat')
    expect(paths).toContain('/learning')
    expect(paths).toContain('/profile')
  })

  it('根路径应重定向到/login', () => {
    const routes = router.getRoutes()
    const rootRoute = routes.find(r => r.path === '/')
    expect(rootRoute).toBeDefined()
    expect(rootRoute.redirect).toBe('/login')
  })

  it('需要认证的路由应有requiresAuth元信息', () => {
    const routes = router.getRoutes()
    const chatRoute = routes.find(r => r.path === '/chat')
    const learningRoute = routes.find(r => r.path === '/learning')
    const profileRoute = routes.find(r => r.path === '/profile')
    expect(chatRoute?.meta?.requiresAuth).toBe(true)
    expect(learningRoute?.meta?.requiresAuth).toBe(true)
    expect(profileRoute?.meta?.requiresAuth).toBe(true)
  })

  it('登录路由不需要认证', () => {
    const routes = router.getRoutes()
    const loginRoute = routes.find(r => r.path === '/login')
    expect(loginRoute?.meta?.requiresAuth).toBeFalsy()
  })
})
