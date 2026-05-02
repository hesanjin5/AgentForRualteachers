<template>
  <div class="chat-view">
    <div class="chat-header">
      <h2>智能对话</h2>
      <div class="header-actions">
        <label class="upload-btn" :class="{ disabled: uploading }">
          <span v-if="uploading">上传中 {{ uploadProgress }}%</span>
          <span v-else>📎 上传文件</span>
          <input type="file" @change="handleFileUpload" :disabled="uploading" accept=".txt,.md,.pdf,.doc,.docx" />
        </label>
        <div v-if="uploadResult" class="upload-result" :class="uploadResult.status">
          {{ uploadResult.message }}
          <span v-if="uploadResult.status === 'success'" class="rag-badge">已入库</span>
        </div>
        <button class="new-chat-btn" @click="newChat">＋ 新对话</button>
      </div>
    </div>
    <div class="chat-messages" ref="messagesContainer">
      <div v-if="messages.length === 0" class="welcome">
        <div class="welcome-icon">🏫</div>
        <h3>乡村教师AI助手</h3>
        <p>我可以帮你备课、分析学情、生成教案，请随时提问</p>
        <div class="quick-actions">
          <button @click="sendQuick('帮我生成一份三年级数学教案')">📝 生成教案</button>
          <button @click="sendQuick('分析一下班级学情')">📊 学情分析</button>
          <button @click="sendQuick('给我推荐一些教学资源')">🔍 教学资源</button>
        </div>
      </div>
      <div v-for="(msg, i) in messages" :key="i" class="message" :class="msg.role">
        <div class="message-avatar">{{ msg.role === 'user' ? '👤' : '🤖' }}</div>
        <div class="message-body">
          <div class="message-content" v-html="renderMarkdown(msg.content)"></div>
          <div v-if="msg.usedRag" class="rag-tag">📚 已参考知识库</div>
          <div v-if="msg.sources && msg.sources.length" class="sources">
            <span class="sources-label">参考来源：</span>
            <span v-for="(s, si) in msg.sources" :key="si" class="source-item">
              {{ s.metadata?.filename || `来源${si+1}` }} ({{ (s.score * 100).toFixed(0) }}%)
            </span>
          </div>
        </div>
      </div>
      <div v-if="loading" class="message assistant">
        <div class="message-avatar">🤖</div>
        <div class="message-body"><div class="typing-indicator"><span></span><span></span><span></span></div></div>
      </div>
    </div>
    <div class="chat-input-area">
      <div class="input-wrapper">
        <textarea
          v-model="inputText"
          @keydown.enter.exact="handleEnter"
          placeholder="输入消息，按 Enter 发送..."
          rows="1"
          ref="inputRef"
        ></textarea>
        <button class="send-btn" @click="sendMessage" :disabled="!inputText.trim() || loading">
          ➤
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { chatApi, uploadApi } from '../api/index.js'

export default {
  name: 'ChatView',
  data() {
    return { messages: [], inputText: '', loading: false, uploading: false, uploadProgress: 0, uploadResult: null }
  },
  methods: {
    handleEnter(e) {
      if (!e.shiftKey) { e.preventDefault(); this.sendMessage() }
    },
    async sendMessage() {
      const text = this.inputText.trim()
      if (!text || this.loading) return
      this.messages.push({ role: 'user', content: text })
      this.inputText = ''
      this.loading = true
      this.$nextTick(() => this.scrollToBottom())
      try {
        const apiMessages = this.messages.filter(m => m.role === 'user' || m.role === 'assistant').map(m => ({ role: m.role, content: m.content }))
        const { data } = await chatApi.sendMessage(apiMessages)
        this.messages.push({
          role: 'assistant',
          content: data.response,
          usedRag: data.used_rag,
          sources: data.sources || [],
        })
      } catch (e) {
        this.messages.push({ role: 'assistant', content: `❌ 请求失败：${e.response?.data?.detail || e.message}` })
      }
      this.loading = false
      this.$nextTick(() => this.scrollToBottom())
    },
    sendQuick(text) { this.inputText = text; this.sendMessage() },
    newChat() { this.messages = [] },
    async handleFileUpload(e) {
      const file = e.target.files[0]
      if (!file) return
      this.uploading = true
      this.uploadProgress = 0
      this.uploadResult = null
      try {
        const { data } = await uploadApi.uploadFile(file, (e) => {
          this.uploadProgress = Math.round((e.loaded / e.total) * 100)
        })
        this.uploadResult = data
        setTimeout(() => { this.uploadResult = null }, 5000)
      } catch (e) {
        this.uploadResult = { status: 'failed', message: '上传失败：' + (e.response?.data?.detail || e.message) }
      }
      this.uploading = false
      e.target.value = ''
    },
    renderMarkdown(text) {
      if (!text) return ''
      return text
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/```(\w*)\n([\s\S]*?)```/g, '<pre><code>$2</code></pre>')
        .replace(/`([^`]+)`/g, '<code>$1</code>')
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.+?)\*/g, '<em>$1</em>')
        .replace(/^### (.+)$/gm, '<h3>$1</h3>')
        .replace(/^## (.+)$/gm, '<h2>$1</h2>')
        .replace(/^# (.+)$/gm, '<h1>$1</h1>')
        .replace(/^- (.+)$/gm, '<li>$1</li>')
        .replace(/\n/g, '<br>')
    },
    scrollToBottom() {
      const c = this.$refs.messagesContainer
      if (c) c.scrollTop = c.scrollHeight
    },
  },
  mounted() { chatApi.startConversation() },
}
</script>

<style scoped>
.chat-view { display: flex; flex-direction: column; height: 100%; background: #f5f6fa; }
.chat-header { display: flex; align-items: center; justify-content: space-between; padding: 12px 24px; background: #fff; border-bottom: 1px solid #e8e8e8; flex-shrink: 0; }
.chat-header h2 { font-size: 16px; font-weight: 600; color: #1a1a2e; }
.header-actions { display: flex; align-items: center; gap: 12px; }
.upload-btn { display: inline-flex; align-items: center; gap: 4px; padding: 6px 14px; border-radius: 6px; background: #f0f2f5; color: #555; font-size: 13px; cursor: pointer; border: 1px solid #d9d9d9; transition: all 0.2s; }
.upload-btn:hover { background: #e6f0ff; border-color: #2b5797; color: #2b5797; }
.upload-btn.disabled { opacity: 0.6; cursor: not-allowed; }
.upload-btn input { display: none; }
.upload-result { font-size: 12px; padding: 4px 10px; border-radius: 4px; }
.upload-result.success { background: #f0fff4; color: #389e0d; }
.upload-result.failed { background: #fff2f0; color: #cf1322; }
.rag-badge { background: #2b5797; color: #fff; padding: 1px 6px; border-radius: 3px; font-size: 11px; margin-left: 6px; }
.new-chat-btn { padding: 6px 14px; border-radius: 6px; background: #2b5797; color: #fff; border: none; font-size: 13px; cursor: pointer; transition: background 0.2s; }
.new-chat-btn:hover { background: #1e3f6f; }
.chat-messages { flex: 1; overflow-y: auto; padding: 20px 0; }
.welcome { text-align: center; padding: 60px 20px; color: #888; }
.welcome-icon { font-size: 48px; margin-bottom: 16px; }
.welcome h3 { font-size: 20px; color: #1a1a2e; margin-bottom: 8px; }
.welcome p { font-size: 14px; margin-bottom: 24px; }
.quick-actions { display: flex; gap: 12px; justify-content: center; flex-wrap: wrap; }
.quick-actions button { padding: 8px 16px; border-radius: 20px; border: 1px solid #d9d9d9; background: #fff; cursor: pointer; font-size: 13px; transition: all 0.2s; }
.quick-actions button:hover { border-color: #2b5797; color: #2b5797; background: #f0f5ff; }
.message { display: flex; padding: 16px 24px; gap: 12px; }
.message.user { background: #fff; }
.message.assistant { background: transparent; }
.message-avatar { width: 32px; height: 32px; border-radius: 4px; display: flex; align-items: center; justify-content: center; font-size: 18px; flex-shrink: 0; background: #f0f2f5; }
.message.user .message-avatar { background: #2b5797; }
.message-body { flex: 1; min-width: 0; }
.message-content { font-size: 14px; line-height: 1.7; color: #1a1a2e; word-break: break-word; }
.message-content :deep(pre) { background: #1e1e1e; color: #d4d4d4; padding: 12px; border-radius: 6px; overflow-x: auto; margin: 8px 0; }
.message-content :deep(code) { background: #f0f2f5; padding: 2px 6px; border-radius: 3px; font-size: 13px; }
.message-content :deep(pre code) { background: none; padding: 0; }
.message-content :deep(h1), .message-content :deep(h2), .message-content :deep(h3) { margin: 8px 0 4px; }
.rag-tag { display: inline-block; margin-top: 8px; padding: 2px 8px; background: #e6f7ff; color: #2b5797; border-radius: 4px; font-size: 12px; }
.sources { margin-top: 6px; font-size: 12px; color: #888; }
.sources-label { font-weight: 500; }
.source-item { display: inline-block; background: #f5f5f5; padding: 1px 6px; border-radius: 3px; margin: 2px 4px; }
.typing-indicator { display: flex; gap: 4px; padding: 8px 0; }
.typing-indicator span { width: 8px; height: 8px; border-radius: 50%; background: #bbb; animation: typing 1.4s infinite; }
.typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.4s; }
@keyframes typing { 0%, 60%, 100% { transform: translateY(0); opacity: 0.4; } 30% { transform: translateY(-8px); opacity: 1; } }
.chat-input-area { padding: 16px 24px; background: #fff; border-top: 1px solid #e8e8e8; flex-shrink: 0; }
.input-wrapper { display: flex; align-items: flex-end; gap: 8px; background: #f5f6fa; border-radius: 12px; padding: 8px 12px; border: 1px solid #e8e8e8; transition: border-color 0.2s; }
.input-wrapper:focus-within { border-color: #2b5797; }
.input-wrapper textarea { flex: 1; border: none; outline: none; background: transparent; font-size: 14px; resize: none; max-height: 120px; line-height: 1.5; font-family: inherit; }
.send-btn { width: 36px; height: 36px; border-radius: 8px; border: none; background: #2b5797; color: #fff; font-size: 16px; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: background 0.2s; flex-shrink: 0; }
.send-btn:disabled { background: #ccc; cursor: not-allowed; }
.send-btn:not(:disabled):hover { background: #1e3f6f; }
</style>
