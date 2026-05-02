<template>
  <div class="chat-view">
    <div class="chat-header">
      <h2>学习小伙伴</h2>
    </div>
    <div class="chat-messages" ref="messagesContainer">
      <div v-if="messages.length === 0" class="welcome">
        <div class="welcome-icon">🌟</div>
        <h3>你好呀！我是你的学习小伙伴</h3>
        <p>有什么不懂的都可以问我哦～</p>
        <div class="quick-actions">
          <button @click="sendQuick('帮我复习一下薄弱的知识点')">📖 复习薄弱点</button>
          <button @click="sendQuick('给我出几道练习题吧')">✏️ 做练习</button>
          <button @click="sendQuick('什么是分数？')">❓ 问问题</button>
        </div>
      </div>
      <div v-for="(msg, i) in messages" :key="i" class="message" :class="msg.role">
        <div class="message-avatar">{{ msg.role === 'user' ? '😊' : '🤖' }}</div>
        <div class="message-body">
          <div class="message-content" v-html="renderMarkdown(msg.content)"></div>
          <div v-if="msg.usedRag" class="rag-tag">📚 参考了知识库</div>
        </div>
      </div>
      <div v-if="loading" class="message assistant">
        <div class="message-avatar">🤖</div>
        <div class="message-body"><div class="typing-indicator"><span></span><span></span><span></span></div></div>
      </div>
    </div>
    <div class="chat-input-area">
      <div class="input-wrapper">
        <textarea v-model="inputText" @keydown.enter.exact="handleEnter" placeholder="输入消息，按 Enter 发送..." rows="1"></textarea>
        <button class="send-btn" @click="sendMessage" :disabled="!inputText.trim() || loading">➤</button>
      </div>
    </div>
    <nav class="bottom-nav">
      <router-link to="/chat" class="nav-item active"><span class="nav-icon">💬</span><span>对话</span></router-link>
      <router-link to="/learning" class="nav-item"><span class="nav-icon">📈</span><span>学习</span></router-link>
      <router-link to="/profile" class="nav-item"><span class="nav-icon">👤</span><span>我的</span></router-link>
    </nav>
  </div>
</template>
<script>
import { chatApi } from '../api/index.js'
export default {
  name: 'ChatView',
  data() { return { messages: [], inputText: '', loading: false } },
  methods: {
    handleEnter(e) { if (!e.shiftKey) { e.preventDefault(); this.sendMessage() } },
    async sendMessage() {
      const text = this.inputText.trim()
      if (!text || this.loading) return
      this.messages.push({ role: 'user', content: text })
      this.inputText = ''
      this.loading = true
      this.$nextTick(() => this.scrollToBottom())
      try {
        const studentId = parseInt(localStorage.getItem('student_id'))
        const apiMessages = this.messages.filter(m => m.role === 'user' || m.role === 'assistant').map(m => ({ role: m.role, content: m.content }))
        const { data } = await chatApi.send({ messages: apiMessages, student_id: studentId })
        this.messages.push({ role: 'assistant', content: data.response, usedRag: data.used_rag })
      } catch (e) {
        this.messages.push({ role: 'assistant', content: '❌ 出错了：' + (e.response?.data?.detail || e.message) })
      }
      this.loading = false
      this.$nextTick(() => this.scrollToBottom())
    },
    sendQuick(text) { this.inputText = text; this.sendMessage() },
    renderMarkdown(text) {
      if (!text) return ''
      return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/\n/g, '<br>')
    },
    scrollToBottom() { const c = this.$refs.messagesContainer; if (c) c.scrollTop = c.scrollHeight },
  },
}
</script>
<style scoped>
.chat-view { display: flex; flex-direction: column; height: 100%; background: #f7f8fc; }
.chat-header { padding: 12px 16px; background: #fff; border-bottom: 1px solid #eee; text-align: center; flex-shrink: 0; }
.chat-header h2 { font-size: 16px; font-weight: 600; color: #333; }
.chat-messages { flex: 1; overflow-y: auto; padding: 16px 0; }
.welcome { text-align: center; padding: 40px 16px; }
.welcome-icon { font-size: 48px; margin-bottom: 12px; }
.welcome h3 { font-size: 18px; color: #333; margin-bottom: 8px; }
.welcome p { font-size: 14px; color: #888; margin-bottom: 20px; }
.quick-actions { display: flex; gap: 8px; justify-content: center; flex-wrap: wrap; }
.quick-actions button { padding: 8px 14px; border-radius: 20px; border: 1px solid #ddd; background: #fff; cursor: pointer; font-size: 13px; }
.quick-actions button:hover { border-color: #5b7ff5; color: #5b7ff5; }
.message { display: flex; padding: 12px 16px; gap: 10px; }
.message.user { background: #fff; }
.message.assistant { background: transparent; }
.message-avatar { width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 16px; flex-shrink: 0; background: #eef; }
.message.user .message-avatar { background: #5b7ff5; }
.message-body { flex: 1; min-width: 0; }
.message-content { font-size: 14px; line-height: 1.6; color: #333; word-break: break-word; }
.rag-tag { display: inline-block; margin-top: 6px; padding: 2px 8px; background: #eef; color: #5b7ff5; border-radius: 4px; font-size: 12px; }
.typing-indicator { display: flex; gap: 4px; padding: 6px 0; }
.typing-indicator span { width: 7px; height: 7px; border-radius: 50%; background: #bbb; animation: typing 1.4s infinite; }
.typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.4s; }
@keyframes typing { 0%,60%,100% { transform: translateY(0); opacity: 0.4; } 30% { transform: translateY(-6px); opacity: 1; } }
.chat-input-area { padding: 10px 16px; background: #fff; border-top: 1px solid #eee; flex-shrink: 0; }
.input-wrapper { display: flex; align-items: flex-end; gap: 8px; background: #f5f6fa; border-radius: 24px; padding: 8px 12px; border: 1px solid #e8e8e8; }
.input-wrapper:focus-within { border-color: #5b7ff5; }
.input-wrapper textarea { flex: 1; border: none; outline: none; background: transparent; font-size: 14px; resize: none; max-height: 100px; line-height: 1.4; font-family: inherit; }
.send-btn { width: 32px; height: 32px; border-radius: 50%; border: none; background: #5b7ff5; color: #fff; font-size: 14px; cursor: pointer; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.send-btn:disabled { background: #ccc; cursor: not-allowed; }
.bottom-nav { display: flex; background: #fff; border-top: 1px solid #eee; flex-shrink: 0; }
.nav-item { flex: 1; display: flex; flex-direction: column; align-items: center; padding: 8px 0; color: #888; text-decoration: none; font-size: 11px; gap: 2px; }
.nav-item.active { color: #5b7ff5; }
.nav-icon { font-size: 18px; }
</style>
