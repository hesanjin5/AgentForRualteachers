<template>
  <div class="chat-page">
    <header class="header">
      <div class="header-left">
        <span class="header-avatar">😊</span>
        <span class="header-title">学习小伙伴</span>
      </div>
      <div class="header-right">
        <span class="header-status">在线</span>
      </div>
    </header>

    <div class="messages" ref="messagesRef">
      <div v-for="(msg, index) in messages" :key="index" :class="['message-row', msg.role === 'user' ? 'user' : 'ai']">
        <div v-if="msg.role === 'ai'" class="avatar-small">😊</div>
        <div :class="['bubble', msg.role === 'user' ? 'user-bubble' : 'ai-bubble']">
          <div v-html="renderMarkdown(msg.content)"></div>
        </div>
      </div>
      <div v-if="loading" class="message-row ai">
        <div class="avatar-small">😊</div>
        <div class="bubble ai-bubble typing">
          <span class="dot"></span>
          <span class="dot"></span>
          <span class="dot"></span>
        </div>
      </div>
    </div>

    <div class="input-area">
      <label class="upload-btn">
        📷
        <input type="file" accept="image/*" @change="handleImageUpload" hidden />
      </label>
      <input v-model="inputText" type="text" placeholder="问我任何学习问题~" class="chat-input" @keyup.enter="sendMessage" />
      <button class="send-btn" @click="sendMessage" :disabled="!inputText.trim() || loading">发送</button>
    </div>

    <nav class="bottom-nav">
      <div class="nav-item active">
        <span class="nav-icon">💬</span>
        <span class="nav-label">对话</span>
      </div>
      <div class="nav-item" @click="$router.push('/learning')">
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
import { ref, onMounted, nextTick } from 'vue'
import api from '../api/index.js'

const messages = ref([])
const inputText = ref('')
const loading = ref(false)
const messagesRef = ref(null)

onMounted(() => {
  messages.value.push({
    role: 'ai',
    content: '嗨！我是你的学习小伙伴😊 有什么不懂的尽管问我吧！'
  })
})

const renderMarkdown = (text) => {
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br>')
    .replace(/^- (.*)/gm, '• $1')
}

const scrollToBottom = async () => {
  await nextTick()
  if (messagesRef.value) {
    messagesRef.value.scrollTop = messagesRef.value.scrollHeight
  }
}

const sendMessage = async () => {
  const text = inputText.value.trim()
  if (!text || loading.value) return

  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  loading.value = true
  await scrollToBottom()

  try {
    const studentId = parseInt(localStorage.getItem('student_id'))
    const chatMessages = messages.value
      .filter(m => m.role === 'user' || m.role === 'ai')
      .map(m => ({ role: m.role === 'ai' ? 'assistant' : m.role, content: m.content }))

    const res = await api.chat.send({ messages: chatMessages, student_id: studentId })
    messages.value.push({ role: 'ai', content: res.data.response })
  } catch (e) {
    messages.value.push({ role: 'ai', content: '抱歉，我遇到了一点问题😅 请稍后再试~' })
  } finally {
    loading.value = false
    await scrollToBottom()
  }
}

const handleImageUpload = (event) => {
  const file = event.target.files[0]
  if (file) {
    messages.value.push({ role: 'user', content: `[图片] ${file.name}` })
  }
}
</script>

<style scoped>
.chat-page {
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
  z-index: 10;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.header-avatar {
  font-size: 28px;
}

.header-title {
  font-size: 20px;
  font-weight: 700;
  color: #FF8C42;
}

.header-status {
  font-size: 13px;
  color: #4CAF50;
  background: #E8F5E9;
  padding: 4px 12px;
  border-radius: 20px;
}

.messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.message-row {
  display: flex;
  align-items: flex-start;
  gap: 8px;
}

.message-row.user {
  justify-content: flex-end;
}

.avatar-small {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, #FF8C42, #FFB347);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  flex-shrink: 0;
}

.bubble {
  max-width: 75%;
  padding: 12px 16px;
  border-radius: 16px;
  font-size: 15px;
  line-height: 1.6;
  word-break: break-word;
}

.ai-bubble {
  background: white;
  color: #333;
  border-bottom-left-radius: 4px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.user-bubble {
  background: linear-gradient(135deg, #FF8C42, #FF6B2B);
  color: white;
  border-bottom-right-radius: 4px;
}

.typing {
  display: flex;
  gap: 4px;
  padding: 16px;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #FFB347;
  animation: bounce 1.4s ease-in-out infinite;
}

.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes bounce {
  0%, 80%, 100% { transform: translateY(0); }
  40% { transform: translateY(-8px); }
}

.input-area {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: white;
  box-shadow: 0 -2px 8px rgba(0,0,0,0.06);
}

.upload-btn {
  font-size: 24px;
  cursor: pointer;
  padding: 4px;
}

.chat-input {
  flex: 1;
  height: 44px;
  border: 2px solid #FFE8D6;
  border-radius: 22px;
  padding: 0 16px;
  font-size: 15px;
  outline: none;
  transition: border-color 0.3s;
}

.chat-input:focus {
  border-color: #FF8C42;
}

.send-btn {
  height: 44px;
  padding: 0 20px;
  border-radius: 22px;
  border: none;
  background: linear-gradient(135deg, #FF8C42, #FF6B2B);
  color: white;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.send-btn:hover:not(:disabled) {
  transform: scale(1.05);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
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

.nav-item.active {
  background: #FFF0E6;
}

.nav-icon {
  font-size: 22px;
}

.nav-label {
  font-size: 12px;
  color: #666;
}

.nav-item.active .nav-label {
  color: #FF8C42;
  font-weight: 600;
}
</style>
