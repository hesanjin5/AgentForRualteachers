<template>
  <div class="login-page">
    <div class="decorations">
      <div class="star star-1">⭐</div>
      <div class="star star-2">📚</div>
      <div class="star star-3">🌟</div>
      <div class="star star-4">✏️</div>
      <div class="star star-5">🎨</div>
    </div>
    <div class="login-card">
      <div class="avatar">
        <div class="face">😊</div>
      </div>
      <h1 class="title">学习小伙伴</h1>
      <p class="subtitle">欢迎回来！让我们一起学习吧~</p>
      <div class="form">
        <div class="input-group">
          <span class="input-icon">👤</span>
          <input v-model="name" type="text" placeholder="请输入你的姓名" class="input" @keyup.enter="handleLogin" />
        </div>
        <div class="input-group">
          <span class="input-icon">🏫</span>
          <input v-model="className" type="text" placeholder="请输入你的班级" class="input" @keyup.enter="handleLogin" />
        </div>
        <button class="login-btn" @click="handleLogin" :disabled="loading">
          <span v-if="!loading">开始学习 🚀</span>
          <span v-else>登录中...</span>
        </button>
        <p v-if="error" class="error-msg">{{ error }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { authApi } from '../api/index.js'

const router = useRouter()
const name = ref('')
const className = ref('')
const loading = ref(false)
const error = ref('')

const handleLogin = async () => {
  if (!name.value.trim() || !className.value.trim()) {
    error.value = '请填写姓名和班级哦~'
    return
  }
  loading.value = true
  error.value = ''
  try {
    const res = await authApi.login({ name: name.value.trim(), class_name: className.value.trim() })
    localStorage.setItem('student_id', res.data.student_id)
    localStorage.setItem('student_name', res.data.name)
    router.push('/chat')
  } catch (e) {
    error.value = e.response?.data?.detail || '登录失败，请检查姓名和班级~'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #FFF8F0 0%, #FFE8D6 50%, #FFD4B8 100%);
  position: relative;
  overflow: hidden;
}

.decorations {
  position: absolute;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.star {
  position: absolute;
  font-size: 24px;
  animation: float 3s ease-in-out infinite;
}
.star-1 { top: 10%; left: 10%; animation-delay: 0s; }
.star-2 { top: 20%; right: 15%; animation-delay: 0.5s; }
.star-3 { bottom: 20%; left: 15%; animation-delay: 1s; }
.star-4 { bottom: 10%; right: 10%; animation-delay: 1.5s; }
.star-5 { top: 50%; left: 5%; animation-delay: 2s; }

@keyframes float {
  0%, 100% { transform: translateY(0) rotate(0deg); }
  50% { transform: translateY(-15px) rotate(10deg); }
}

.login-card {
  background: white;
  border-radius: 24px;
  padding: 48px 40px;
  width: 400px;
  max-width: 90vw;
  box-shadow: 0 8px 32px rgba(255, 140, 66, 0.15);
  text-align: center;
  z-index: 1;
}

.avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #FF8C42, #FFB347);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 20px;
  box-shadow: 0 4px 16px rgba(255, 140, 66, 0.3);
}

.face {
  font-size: 40px;
}

.title {
  font-size: 28px;
  font-weight: 700;
  color: #FF8C42;
  margin-bottom: 8px;
}

.subtitle {
  font-size: 16px;
  color: #999;
  margin-bottom: 32px;
}

.form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.input-group {
  display: flex;
  align-items: center;
  background: #FFF8F0;
  border-radius: 12px;
  padding: 0 16px;
  border: 2px solid transparent;
  transition: border-color 0.3s;
}

.input-group:focus-within {
  border-color: #FF8C42;
}

.input-icon {
  font-size: 20px;
  margin-right: 12px;
}

.input {
  flex: 1;
  height: 48px;
  border: none;
  background: transparent;
  font-size: 16px;
  color: #333;
  outline: none;
}

.input::placeholder {
  color: #ccc;
}

.login-btn {
  height: 52px;
  border-radius: 16px;
  border: none;
  background: linear-gradient(135deg, #FF8C42, #FF6B2B);
  color: white;
  font-size: 18px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-top: 8px;
}

.login-btn:hover:not(:disabled) {
  transform: translateY(-3px);
  box-shadow: 0 6px 20px rgba(255, 107, 43, 0.4);
}

.login-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.error-msg {
  color: #FF6B6B;
  font-size: 14px;
  margin-top: 4px;
}
</style>
