<template>
  <div class="chat-container">
    <div class="chat-header">
      <h3>智能对话</h3>
      <div class="actions">
        <el-button type="primary" @click="startNewChat" :icon="Plus">新对话</el-button>
        <el-button type="danger" @click="endChat" :icon="CircleClose">结束对话</el-button>
      </div>
    </div>
    
    <div class="chat-body">
      <div class="messages" ref="messagesRef">
        <div v-for="(msg, index) in messages" :key="index" :class="['message', msg.role]">
          <div class="avatar">
            <el-avatar :icon="msg.role === 'user' ? User : ChatDotRound" />
          </div>
          <div class="content">
            <div class="text" v-html="renderMarkdown(msg.content)"></div>
          </div>
        </div>
        <div v-if="isLoading" class="message assistant">
          <div class="avatar"><el-avatar :icon="ChatDotRound" /></div>
          <div class="content">
            <div class="loading">思考中...</div>
          </div>
        </div>
      </div>
      
      <div class="upload-area">
        <el-upload drag action="/api/upload" multiple :on-success="handleUploadSuccess">
          <el-icon class="el-icon--upload"><upload-filled /></el-icon>
          <div class="el-upload__text">拖拽文件到此处或<em>点击上传</em></div>
        </el-upload>
      </div>
      
      <div class="input-area">
        <el-input
          v-model="inputMessage"
          type="textarea"
          :rows="3"
          placeholder="输入您的问题..."
          @keydown.enter.ctrl="sendMessage"
        />
        <el-button type="primary" @click="sendMessage" :loading="isLoading" :icon="Promotion">发送</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { chatApi } from '../api'
import MarkdownIt from 'markdown-it'
import { Plus, CircleClose, Promotion, User, ChatDotRound, UploadFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const messages = ref([])
const inputMessage = ref('')
const isLoading = ref(false)
const messagesRef = ref(null)
const md = new MarkdownIt()

const renderMarkdown = (content) => md.render(content)

const sendMessage = async () => {
  if (!inputMessage.value.trim() || isLoading.value) return
  const userMsg = { role: 'user', content: inputMessage.value }
  messages.value.push(userMsg)
  isLoading.value = true
  inputMessage.value = ''
  
  try {
    const response = await chatApi.sendMessage(messages.value)
    messages.value.push({ role: 'assistant', content: response.data.response })
  } catch (e) {
    ElMessage.error('发送失败')
  } finally {
    isLoading.value = false
    await nextTick()
    messagesRef.value?.scrollTo({ top: messagesRef.value.scrollHeight })
  }
}

const startNewChat = async () => {
  messages.value = []
  await chatApi.startConversation()
  ElMessage.success('新对话已开始')
}

const endChat = async () => {
  await chatApi.endConversation()
  ElMessage.info('对话已结束')
}

const handleUploadSuccess = (res) => {
  ElMessage.success('文件上传成功')
}

onMounted(() => {
  startNewChat()
})
</script>

<style scoped>
.chat-container { height: 100%; display: flex; flex-direction: column; }
.chat-header { display: flex; justify-content: space-between; align-items: center; padding: 16px; border-bottom: 1px solid #e4e7ed; }
.chat-body { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.messages { flex: 1; overflow-y: auto; padding: 16px; }
.message { display: flex; gap: 12px; margin-bottom: 16px; }
.message.user { flex-direction: row-reverse; }
.content { background: #f5f7fa; padding: 12px 16px; border-radius: 8px; max-width: 70%; }
.message.user .content { background: #409eff; color: white; }
.input-area { padding: 16px; border-top: 1px solid #e4e7ed; display: flex; gap: 12px; }
.upload-area { padding: 8px 16px; }
</style>
