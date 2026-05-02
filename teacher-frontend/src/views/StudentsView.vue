<template>
  <div class="students-view">
    <h3>学生管理</h3>
    <el-button type="primary" @click="showAddDialog = true" :icon="Plus">添加学生</el-button>
    
    <el-table :data="students" style="width: 100%; margin-top: 16px;">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="姓名" />
      <el-table-column prop="grade" label="年级" />
      <el-table-column prop="class_name" label="班级" />
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button size="small" @click="viewStudent(row.id)">查看</el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <el-dialog v-model="showAddDialog" title="添加学生">
      <el-form :model="newStudent" label-width="80px">
        <el-form-item label="姓名">
          <el-input v-model="newStudent.name" />
        </el-form-item>
        <el-form-item label="年级">
          <el-input v-model="newStudent.grade" />
        </el-form-item>
        <el-form-item label="班级">
          <el-input v-model="newStudent.class_name" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="addStudent">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { studentApi } from '../api'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const students = ref([])
const showAddDialog = ref(false)
const newStudent = ref({ name: '', grade: '', class_name: '' })

const loadStudents = async () => {
  const res = await studentApi.list()
  students.value = res.data
}

const addStudent = async () => {
  await studentApi.create(newStudent.value)
  showAddDialog.value = false
  ElMessage.success('添加成功')
  loadStudents()
}

const viewStudent = (id) => {
  ElMessage.info(`查看学生ID: ${id}`)
}

onMounted(loadStudents)
</script>

<style scoped>
.students-view { padding: 20px; }
</style>
