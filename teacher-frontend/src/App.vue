<template>
  <div class="app-layout">
    <aside class="sidebar">
      <div class="sidebar-logo">
        <span class="logo-icon">🏫</span>
        <span class="logo-text">乡村教师AI</span>
      </div>
      <nav class="sidebar-nav">
        <router-link to="/" class="nav-item" :class="{ active: $route.path === '/' }">
          <span class="nav-icon">💬</span>
          <span class="nav-label">智能对话</span>
        </router-link>
        <router-link to="/lesson" class="nav-item" :class="{ active: $route.path === '/lesson' }">
          <span class="nav-icon">📝</span>
          <span class="nav-label">教案生成</span>
        </router-link>
        <router-link to="/analysis" class="nav-item" :class="{ active: $route.path === '/analysis' }">
          <span class="nav-icon">📊</span>
          <span class="nav-label">学情分析</span>
        </router-link>
        <router-link to="/students" class="nav-item" :class="{ active: $route.path === '/students' }">
          <span class="nav-icon">👥</span>
          <span class="nav-label">学生管理</span>
        </router-link>
      </nav>
    </aside>
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script>
export default { name: 'App' }
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body, #app { height: 100%; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif; }
.app-layout { display: flex; height: 100%; background: #f5f6fa; }
.sidebar { width: 220px; background: #2b5797; color: #fff; display: flex; flex-direction: column; flex-shrink: 0; }
.sidebar-logo { padding: 20px 16px; display: flex; align-items: center; gap: 10px; border-bottom: 1px solid rgba(255,255,255,0.15); }
.logo-icon { font-size: 28px; }
.logo-text { font-size: 18px; font-weight: 600; letter-spacing: 1px; }
.sidebar-nav { padding: 12px 8px; flex: 1; display: flex; flex-direction: column; gap: 4px; }
.nav-item { display: flex; align-items: center; gap: 10px; padding: 12px 16px; border-radius: 8px; color: rgba(255,255,255,0.8); text-decoration: none; font-size: 14px; transition: all 0.2s; }
.nav-item:hover { background: rgba(255,255,255,0.12); color: #fff; }
.nav-item.active { background: rgba(255,255,255,0.2); color: #fff; font-weight: 500; }
.nav-icon { font-size: 18px; }
.nav-label { white-space: nowrap; }
.main-content { flex: 1; overflow: hidden; display: flex; flex-direction: column; }
</style>
