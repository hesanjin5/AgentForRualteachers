<template>
  <div class="page">
    <div class="page-header"><h2>学情分析</h2></div>
    <div class="page-body">
      <div class="card" v-if="students.length">
        <div class="form-group"><label>选择学生</label>
          <select v-model="selectedStudent"><option :value="null">请选择</option><option v-for="s in students" :key="s.id" :value="s.id">{{ s.name }} ({{ s.grade }}{{ s.class_name }})</option></select>
        </div>
        <button class="primary-btn" @click="runAnalysis" :disabled="!selectedStudent || analyzing">{{ analyzing ? '分析中...' : '开始分析' }}</button>
      </div>
      <div v-else class="empty">暂无学生数据，请先添加学生</div>
      <div v-if="result" class="card result-card">
        <div class="result" v-html="renderMarkdown(result)"></div>
      </div>
    </div>
  </div>
</template>
<script>
import { studentApi, skillApi } from '../api/index.js'
export default {
  name: 'AnalysisView',
  data() { return { students: [], selectedStudent: null, analyzing: false, result: '' } },
  async mounted() { try { const { data } = await studentApi.list(); this.students = data } catch {} },
  methods: {
    async runAnalysis() {
      if (!this.selectedStudent || this.analyzing) return
      this.analyzing = true; this.result = ''
      try { const { data } = await skillApi.execute('study_analysis', { student_id: this.selectedStudent }); this.result = typeof data.result === 'string' ? data.result : JSON.stringify(data.result, null, 2) } catch (e) { this.result = '分析失败：' + (e.response?.data?.detail || e.message) }
      this.analyzing = false
    },
    renderMarkdown(text) {
      if (!text) return ''
      return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/\n/g, '<br>')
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
.form-group select { width: 100%; padding: 8px 12px; border: 1px solid #d9d9d9; border-radius: 6px; font-size: 14px; outline: none; background: #fff; }
.primary-btn { padding: 6px 16px; border-radius: 6px; background: #2b5797; color: #fff; border: none; font-size: 13px; cursor: pointer; }
.primary-btn:disabled { background: #ccc; cursor: not-allowed; }
.primary-btn:not(:disabled):hover { background: #1e3f6f; }
.empty { text-align: center; padding: 60px; color: #bbb; }
.result-card { max-height: 500px; overflow-y: auto; }
.result { font-size: 14px; line-height: 1.7; white-space: pre-wrap; }
</style>
