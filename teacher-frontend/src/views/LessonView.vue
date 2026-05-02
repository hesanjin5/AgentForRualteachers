<template>
  <div class="lesson-view">
    <h3>智能教案生成</h3>
    <el-form :model="form" label-width="100px" style="max-width: 600px;">
      <el-form-item label="科目">
        <el-input v-model="form.subject" placeholder="如：数学" />
      </el-form-item>
      <el-form-item label="年级">
        <el-input v-model="form.grade" placeholder="如：三年级" />
      </el-form-item>
      <el-form-item label="主题">
        <el-input v-model="form.topic" placeholder="如：分数的认识" />
      </el-form-item>
      <el-form-item label="教学目标">
        <el-input v-model="form.objectives" type="textarea" :rows="3" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="generateLesson" :loading="loading">生成教案</el-button>
      </el-form-item>
    </el-form>
    
    <div v-if="result" class="result">
      <h4>生成的教案</h4>
      <div v-html="renderMarkdown(result)"></div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { skillApi } from '../api'
import MarkdownIt from 'markdown-it'
import { ElMessage } from 'element-plus'

const form = ref({ subject: '', grade: '', topic: '', objectives: '' })
const result = ref(null)
const loading = ref(false)
const md = new MarkdownIt()

const renderMarkdown = (content) => md.render(content)

const generateLesson = async () => {
  loading.value = true
  try {
    const res = await skillApi.execute('lesson_plan', form.value)
    result.value = res.data.result.lesson_plan || res.data.result
  } catch (e) {
    ElMessage.error('生成失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.lesson-view { padding: 20px; }
.result { margin-top: 20px; padding: 16px; background: #f5f7fa; border-radius: 8px; }
</style>
