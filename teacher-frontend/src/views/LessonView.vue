<template>
  <div class="page">
    <div class="page-header"><h2>教案生成</h2></div>
    <div class="page-body">
      <div class="card">
        <div class="form-group"><label>科目</label><input v-model="form.subject" placeholder="如：数学" /></div>
        <div class="form-group"><label>年级</label><input v-model="form.grade" placeholder="如：三年级" /></div>
        <div class="form-group"><label>主题</label><input v-model="form.topic" placeholder="如：分数的认识" /></div>
        <div class="form-group"><label>教学目标</label><textarea v-model="form.objectives" rows="3" placeholder="如：理解分数概念，能读写简单分数"></textarea></div>
        <button class="primary-btn" @click="generate" :disabled="!form.subject || generating">{{ generating ? '生成中...' : '生成教案' }}</button>
      </div>
      <div v-if="result" class="card result-card">
        <div class="result" v-html="renderMarkdown(result)"></div>
      </div>
    </div>
  </div>
</template>
<script>
import { skillApi } from '../api/index.js'
export default {
  name: 'LessonView',
  data() { return { form: { subject: '', grade: '', topic: '', objectives: '' }, generating: false, result: '' } },
  methods: {
    async generate() {
      if (!this.form.subject || this.generating) return
      this.generating = true; this.result = ''
      try { const { data } = await skillApi.execute('lesson_plan', this.form); this.result = typeof data.result === 'string' ? data.result : (data.result?.lesson_plan || JSON.stringify(data.result, null, 2)) } catch (e) { this.result = '生成失败：' + (e.response?.data?.detail || e.message) }
      this.generating = false
    },
    renderMarkdown(text) {
      if (!text) return ''
      return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/^### (.+)$/gm, '<h3>$1</h3>').replace(/^## (.+)$/gm, '<h2>$1</h2>').replace(/^# (.+)$/gm, '<h1>$1</h1>').replace(/^- (.+)$/gm, '<li>$1</li>').replace(/\n/g, '<br>')
    },
  },
}
</script>
<style scoped>
.page { display: flex; flex-direction: column; height: 100%; }
.page-header { display: flex; align-items: center; padding: 16px 24px; background: #fff; border-bottom: 1px solid #e8e8e8; flex-shrink: 0; }
.page-header h2 { font-size: 16px; font-weight: 600; }
.page-body { flex: 1; overflow-y: auto; padding: 20px 24px; }
.card { background: #fff; border-radius: 8px; padding: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); margin-bottom: 16px; }
.form-group { margin-bottom: 12px; }
.form-group label { display: block; font-size: 13px; color: #888; margin-bottom: 4px; }
.form-group input, .form-group textarea { width: 100%; padding: 8px 12px; border: 1px solid #d9d9d9; border-radius: 6px; font-size: 14px; outline: none; font-family: inherit; }
.form-group input:focus, .form-group textarea:focus { border-color: #2b5797; }
.primary-btn { padding: 6px 16px; border-radius: 6px; background: #2b5797; color: #fff; border: none; font-size: 13px; cursor: pointer; }
.primary-btn:disabled { background: #ccc; cursor: not-allowed; }
.primary-btn:not(:disabled):hover { background: #1e3f6f; }
.result-card { max-height: 500px; overflow-y: auto; }
.result { font-size: 14px; line-height: 1.7; }
</style>
