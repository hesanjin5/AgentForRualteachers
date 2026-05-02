<template>
  <div class="learning-page">
    <header class="header">
      <button class="back-btn" @click="$router.push('/chat')">←</button>
      <h1 class="page-title">学习中心 📚</h1>
      <div style="width:36px"></div>
    </header>

    <div class="content" v-if="!pageLoading">
      <div class="progress-card card">
        <div class="progress-ring-wrapper">
          <div class="progress-ring" :style="{ '--progress': progress.mastery_rate * 100 }">
            <span class="progress-number">{{ Math.round(progress.mastery_rate * 100) }}</span>
            <span class="progress-unit">%</span>
          </div>
        </div>
        <div class="progress-stats">
          <div class="stat-item stat-mastered">
            <span class="stat-num">{{ progress.mastered }}</span>
            <span class="stat-label">已掌握 ⭐</span>
          </div>
          <div class="stat-item stat-improving">
            <span class="stat-num">{{ progress.improving }}</span>
            <span class="stat-label">进步中 📈</span>
          </div>
          <div class="stat-item stat-weak">
            <span class="stat-num">{{ progress.weak }}</span>
            <span class="stat-label">需加强 💪</span>
          </div>
        </div>
      </div>

      <div class="score-card card">
        <span class="score-icon">📊</span>
        <div class="score-info">
          <span class="score-value">{{ progress.average_score }}分</span>
          <span class="score-label">平均成绩</span>
        </div>
        <span class="score-exams">共{{ progress.total_exams }}次考试</span>
      </div>

      <div class="section-title">
        <span>薄弱知识点 🎯</span>
        <button class="practice-btn" @click="goPractice">去练习 →</button>
      </div>

      <div v-if="Object.keys(weakPoints).length === 0" class="empty-card card">
        <span class="empty-icon">🎉</span>
        <p>太棒了！没有薄弱知识点！</p>
      </div>

      <div v-for="(points, subject) in weakPoints" :key="subject" class="subject-group">
        <h3 class="subject-title">{{ subject }}</h3>
        <div v-for="point in points" :key="point.topic" class="point-card card">
          <div class="point-header">
            <span class="point-topic">{{ point.topic }}</span>
            <span :class="['point-badge', getMasteryClass(point.mastery_level)]">
              {{ Math.round(point.mastery_level * 100) }}%
            </span>
          </div>
          <div class="point-progress">
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: point.mastery_level * 100 + '%', background: getMasteryColor(point.mastery_level) }"></div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="loading-wrapper">
      <div class="loading-spinner">📚</div>
      <p>加载中...</p>
    </div>

    <nav class="bottom-nav">
      <div class="nav-item" @click="$router.push('/chat')">
        <span class="nav-icon">💬</span>
        <span class="nav-label">对话</span>
      </div>
      <div class="nav-item active">
        <span class="nav-icon">📚</span>
        <span class="nav-label">学习</span>
      </div>
      <div class="nav-item" @click="$router.push('/profile')">
        <span class="nav-icon">👤</span>
        <span class="nav-label">我的</span>
      </div>
    </nav>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { learningApi } from '../api/index.js'

const router = useRouter()
const progress = ref({ mastered: 0, improving: 0, weak: 0, mastery_rate: 0, average_score: 0, total_exams: 0 })
const weakPoints = ref({})
const pageLoading = ref(true)

onMounted(async () => {
  const studentId = parseInt(localStorage.getItem('student_id'))
  try {
    const [progressRes, weakRes] = await Promise.all([
      learningApi.getProgress(studentId),
      learningApi.getWeakPoints(studentId)
    ])
    progress.value = progressRes.data
    weakPoints.value = weakRes.data.weak_points
  } catch (e) {
    console.error('加载数据失败', e)
  } finally {
    pageLoading.value = false
  }
})

const getMasteryClass = (level) => {
  if (level < 0.4) return 'level-danger'
  if (level < 0.6) return 'level-warning'
  if (level < 0.8) return 'level-medium'
  return 'level-good'
}

const getMasteryColor = (level) => {
  if (level < 0.4) return '#FF6B6B'
  if (level < 0.6) return '#FF8C42'
  if (level < 0.8) return '#FFC107'
  return '#4CAF50'
}

const goPractice = () => {
  router.push('/chat')
}
</script>

<style scoped>
.learning-page {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #FFF8F0;
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px;
  background: white;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.back-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: none;
  background: #FFF0E6;
  font-size: 18px;
  cursor: pointer;
  color: #FF8C42;
}

.page-title {
  font-size: 20px;
  font-weight: 700;
  color: #333;
}

.content {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.card {
  background: white;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  margin-bottom: 12px;
}

.progress-card {
  display: flex;
  align-items: center;
  gap: 24px;
}

.progress-ring-wrapper {
  flex-shrink: 0;
}

.progress-ring {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: conic-gradient(#4CAF50 calc(var(--progress) * 1%), #FFE8D6 0);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.progress-ring::before {
  content: '';
  width: 76px;
  height: 76px;
  border-radius: 50%;
  background: white;
  position: absolute;
}

.progress-number, .progress-unit {
  position: relative;
  z-index: 1;
}

.progress-number {
  font-size: 28px;
  font-weight: 700;
  color: #4CAF50;
}

.progress-unit {
  font-size: 14px;
  color: #999;
}

.progress-stats {
  display: flex;
  flex-direction: column;
  gap: 12px;
  flex: 1;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.stat-num {
  font-size: 20px;
  font-weight: 700;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

.stat-mastered .stat-num { color: #4CAF50; }
.stat-improving .stat-num { color: #FFC107; }
.stat-weak .stat-num { color: #FF6B6B; }

.score-card {
  display: flex;
  align-items: center;
  gap: 12px;
}

.score-icon { font-size: 32px; }

.score-info {
  display: flex;
  flex-direction: column;
}

.score-value {
  font-size: 24px;
  font-weight: 700;
  color: #FF8C42;
}

.score-label {
  font-size: 13px;
  color: #999;
}

.score-exams {
  margin-left: auto;
  font-size: 13px;
  color: #999;
}

.section-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 20px 0 12px;
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.practice-btn {
  padding: 6px 16px;
  border-radius: 20px;
  border: none;
  background: linear-gradient(135deg, #FF8C42, #FF6B2B);
  color: white;
  font-size: 14px;
  cursor: pointer;
  transition: transform 0.2s;
}

.practice-btn:hover { transform: scale(1.05); }

.empty-card {
  text-align: center;
  padding: 32px;
}

.empty-icon { font-size: 48px; }
.empty-card p { color: #4CAF50; font-size: 16px; margin-top: 8px; }

.subject-group { margin-bottom: 8px; }

.subject-title {
  font-size: 16px;
  font-weight: 600;
  color: #FF8C42;
  margin-bottom: 8px;
  padding-left: 4px;
}

.point-card { padding: 14px 16px; margin-bottom: 8px; }

.point-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.point-topic {
  font-size: 15px;
  font-weight: 500;
  color: #333;
}

.point-badge {
  font-size: 13px;
  font-weight: 600;
  padding: 2px 10px;
  border-radius: 12px;
}

.level-danger { background: #FFE0E0; color: #FF6B6B; }
.level-warning { background: #FFF0E6; color: #FF8C42; }
.level-medium { background: #FFF8E1; color: #F9A825; }
.level-good { background: #E8F5E9; color: #4CAF50; }

.progress-bar {
  height: 6px;
  background: #F0F0F0;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.5s ease;
}

.loading-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

.loading-spinner {
  font-size: 40px;
  animation: bounce 1s ease-in-out infinite;
}

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.bottom-nav {
  display: flex;
  justify-content: space-around;
  padding: 8px 0;
  background: white;
  box-shadow: 0 -2px 8px rgba(0,0,0,0.06);
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  cursor: pointer;
  padding: 4px 16px;
  border-radius: 12px;
  transition: all 0.3s;
}

.nav-item.active { background: #FFF0E6; }
.nav-icon { font-size: 22px; }
.nav-label { font-size: 12px; color: #666; }
.nav-item.active .nav-label { color: #FF8C42; font-weight: 600; }
</style>
