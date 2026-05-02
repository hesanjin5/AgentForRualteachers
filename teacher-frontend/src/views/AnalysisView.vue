<template>
  <div class="analysis-view">
    <h3>智能学情分析</h3>
    <el-select v-model="selectedStudent" placeholder="选择学生" style="width: 200px; margin: 16px 0;">
      <el-option v-for="s in students" :key="s.id" :label="s.name" :value="s.id" />
    </el-select>
    <el-button type="primary" @click="runAnalysis" :loading="loading">开始分析</el-button>
    
    <div v-if="result" class="result">
      <h4>{{ result.student }} 的学情报告</h4>
      <p>平均分: {{ result.avg_score?.toFixed(1) }}%</p>
      <h5>薄弱知识点:</h5>
      <ul>
        <li v-for="wp in result.weak_knowledge_points" :key="wp.topic">
          {{ wp.topic }} (掌握度: {{ (wp.mastery * 100).toFixed(0) }}%)
        </li>
      </ul>
      <h5>建议:</h5>
      <ul>
        <li v-for="s in result.suggestions" :key="s">{{ s }}</li>
      </ul>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { studentApi, skillApi } from '../api'
import { ElMessage } from 'element-plus'

const students = ref([])
const selectedStudent = ref(null)
const result = ref(null)
const loading = ref(false)

const runAnalysis = async () => {
  if (!selectedStudent.value) return ElMessage.warning('请选择学生')
  loading.value = true
  try {
    const res = await skillApi.execute('study_analysis', { student_id: selectedStudent.value })
    result.value = res.data.result
  } catch (e) {
    ElMessage.error('分析失败')
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  const res = await studentApi.list()
  students.value = res.data
})
</script>

<style scoped>
.analysis-view { padding: 20px; }
.result { margin-top: 20px; padding: 16px; background: #f5f7fa; border-radius: 8px; }
</style>
