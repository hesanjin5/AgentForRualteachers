<template>
  <div class="profile-page">
    <header class="header">
      <button class="back-btn" @click="$router.push('/chat')">←</button>
      <h1 class="page-title">我的信息 👤</h1>
      <div style="width:36px"></div>
    </header>

    <div class="content" v-if="!pageLoading">
      <div class="profile-card card">
        <div class="profile-avatar">😊</div>
        <div class="profile-info">
          <h2 class="profile-name">{{ profile.name }}</h2>
          <p class="profile-class">{{ profile.grade }} · {{ profile.class_name }}</p>
        </div>
      </div>

      <div class="section-title">学习偏好 🎨</div>
      <div class="card preference-card">
        <div class="pref-item" @click="editPreference('learning_style')">
          <span class="pref-label">学习风格</span>
          <span class="pref-value">{{ profile.learning_style || '未设置' }}</span>
          <span class="pref-edit">✏️</span>
        </div>
        <div class="pref-item" @click="editPreference('preferences')">
          <span class="pref-label">学习偏好</span>
          <span class="pref-value">{{ formatPreferences(profile.preferences) }}</span>
          <span class="pref-edit">✏️</span>
        </div>
      </div>

      <div class="section-title">错题本 📝</div>
      <div class="card wrong-card" @click="showWrongQuestions = !showWrongQuestions">
        <div class="wrong-header">
          <span>共 {{ wrongQuestions.length }} 道错题</span>
          <span :class="['expand-icon', { expanded: showWrongQuestions }]">▼</span>
        </div>
      </div>
      <div v-if="showWrongQuestions" class="wrong-list">
        <div v-for="(wq, index) in wrongQuestions" :key="index" class="wrong-item card">
          <div class="wrong-subject">{{ wq.subject }}</div>
          <div class="wrong-question">{{ wq.question }}</div>
          <div class="wrong-source">来自：{{ wq.exam_name }}</div>
        </div>
        <div v-if="wrongQuestions.length === 0" class="empty-wrong card">
          🎉 暂无错题，继续保持！
        </div>
      </div>

      <button class="logout-btn" @click="handleLogout">退出登录</button>
    </div>

    <div v-else class="loading-wrapper">
      <div class="loading-spinner">👤</div>
      <p>加载中...</p>
    </div>

    <nav class="bottom-nav">
      <div class="nav-item" @click="$router.push('/chat')">
        <span class="nav-icon">💬</span>
        <span class="nav-label">对话</span>
      </div>
      <div class="nav-item" @click="$router.push('/learning')">
        <span class="nav-icon">📚</span>
        <span class="nav-label">学习</span>
      </div>
      <div class="nav-item active">
        <span class="nav-icon">👤</span>
        <span class="nav-label">我的</span>
      </div>
    </nav>

    <div v-if="showEditModal" class="modal-overlay" @click.self="showEditModal = false">
      <div class="modal-card">
        <h3 class="modal-title">修改{{ editField === 'learning_style' ? '学习风格' : '学习偏好' }}</h3>
        <input v-model="editValue" class="modal-input" :placeholder="'请输入...'"/>
        <div class="modal-actions">
          <button class="modal-cancel" @click="showEditModal = false">取消</button>
          <button class="modal-confirm" @click="savePreference">保存</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { profileApi, learningApi } from '../api/index.js'

const router = useRouter()
const profile = ref({ name: '', grade: '', class_name: '', learning_style: '', preferences: {} })
const wrongQuestions = ref([])
const pageLoading = ref(true)
const showWrongQuestions = ref(false)
const showEditModal = ref(false)
const editField = ref('')
const editValue = ref('')

onMounted(async () => {
  const studentId = parseInt(localStorage.getItem('student_id'))
  try {
    const [profileRes, wrongRes] = await Promise.all([
      profileApi.get(studentId),
      learningApi.getWrongQuestions(studentId)
    ])
    profile.value = profileRes.data
    wrongQuestions.value = wrongRes.data.wrong_questions
  } catch (e) {
    console.error('加载数据失败', e)
  } finally {
    pageLoading.value = false
  }
})

const formatPreferences = (prefs) => {
  if (!prefs || Object.keys(prefs).length === 0) return '未设置'
  return Object.entries(prefs).map(([k, v]) => `${k}: ${v}`).join(', ')
}

const editPreference = (field) => {
  editField.value = field
  editValue.value = field === 'learning_style' ? (profile.value.learning_style || '') : JSON.stringify(profile.value.preferences || {})
  showEditModal.value = true
}

const savePreference = async () => {
  const studentId = parseInt(localStorage.getItem('student_id'))
  const updates = { student_id: studentId }

  if (editField.value === 'learning_style') {
    updates.learning_style = editValue.value
  } else {
    try {
      updates.preferences = JSON.parse(editValue.value)
    } catch {
      updates.preferences = { custom: editValue.value }
    }
  }

  try {
    await profileApi.update(updates)
    profile.value[editField.value] = editField.value === 'learning_style' ? editValue.value : updates.preferences
    showEditModal.value = false
  } catch (e) {
    console.error('更新失败', e)
  }
}

const handleLogout = () => {
  localStorage.removeItem('student_id')
  localStorage.removeItem('student_name')
  router.push('/login')
}
</script>

<style scoped>
.profile-page {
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

.profile-card {
  display: flex;
  align-items: center;
  gap: 16px;
}

.profile-avatar {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: linear-gradient(135deg, #FF8C42, #FFB347);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 30px;
}

.profile-name {
  font-size: 20px;
  font-weight: 700;
  color: #333;
}

.profile-class {
  font-size: 14px;
  color: #999;
  margin-top: 4px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin: 20px 0 12px;
}

.preference-card { padding: 0; }

.pref-item {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  cursor: pointer;
  transition: background 0.2s;
  border-bottom: 1px solid #F5F5F5;
}

.pref-item:last-child { border-bottom: none; }
.pref-item:hover { background: #FFF8F0; }

.pref-label {
  font-size: 15px;
  color: #666;
  width: 80px;
}

.pref-value {
  flex: 1;
  font-size: 15px;
  color: #333;
  text-align: right;
  margin-right: 8px;
}

.pref-edit { font-size: 16px; }

.wrong-card { cursor: pointer; }
.wrong-card:hover { background: #FFF8F0; }

.wrong-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 15px;
  color: #333;
}

.expand-icon {
  font-size: 12px;
  color: #999;
  transition: transform 0.3s;
}

.expand-icon.expanded { transform: rotate(180deg); }

.wrong-list { margin-top: 8px; }

.wrong-item { padding: 14px 16px; }

.wrong-subject {
  font-size: 13px;
  color: #FF8C42;
  font-weight: 600;
  margin-bottom: 4px;
}

.wrong-question {
  font-size: 15px;
  color: #333;
  line-height: 1.5;
}

.wrong-source {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.empty-wrong {
  text-align: center;
  color: #4CAF50;
  padding: 24px;
}

.logout-btn {
  width: 100%;
  height: 48px;
  border-radius: 16px;
  border: 2px solid #FF6B6B;
  background: white;
  color: #FF6B6B;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  margin-top: 24px;
  transition: all 0.3s;
}

.logout-btn:hover {
  background: #FF6B6B;
  color: white;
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

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0,0,0,0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.modal-card {
  background: white;
  border-radius: 20px;
  padding: 28px;
  width: 340px;
  max-width: 90vw;
}

.modal-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 16px;
  text-align: center;
}

.modal-input {
  width: 100%;
  height: 48px;
  border: 2px solid #FFE8D6;
  border-radius: 12px;
  padding: 0 16px;
  font-size: 15px;
  outline: none;
}

.modal-input:focus { border-color: #FF8C42; }

.modal-actions {
  display: flex;
  gap: 12px;
  margin-top: 16px;
}

.modal-cancel, .modal-confirm {
  flex: 1;
  height: 44px;
  border-radius: 12px;
  border: none;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
}

.modal-cancel {
  background: #F5F5F5;
  color: #666;
}

.modal-confirm {
  background: linear-gradient(135deg, #FF8C42, #FF6B2B);
  color: white;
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
