<template>
  <div class="page">
    <div class="page-header"><h2>学生管理</h2><button class="primary-btn" @click="showAdd = true">＋ 添加学生</button></div>
    <div class="page-body">
      <table class="data-table" v-if="students.length">
        <thead><tr><th>姓名</th><th>年级</th><th>班级</th><th>薄弱科目</th></tr></thead>
        <tbody><tr v-for="s in students" :key="s.id"><td>{{ s.name }}</td><td>{{ s.grade }}</td><td>{{ s.class_name }}</td><td>{{ (s.weak_subjects || []).join('、') || '-' }}</td></tr></tbody>
      </table>
      <div v-else class="empty">暂无学生数据</div>
    </div>
    <div v-if="showAdd" class="modal-overlay" @click.self="showAdd = false">
      <div class="modal">
        <h3>添加学生</h3>
        <div class="form-group"><label>姓名</label><input v-model="newStudent.name" /></div>
        <div class="form-group"><label>年级</label><input v-model="newStudent.grade" /></div>
        <div class="form-group"><label>班级</label><input v-model="newStudent.class_name" /></div>
        <div class="modal-actions"><button class="cancel-btn" @click="showAdd = false">取消</button><button class="primary-btn" @click="addStudent">添加</button></div>
      </div>
    </div>
  </div>
</template>
<script>
import { studentApi } from '../api/index.js'
export default {
  name: 'StudentsView',
  data() { return { students: [], showAdd: false, newStudent: { name: '', grade: '', class_name: '' } } },
  async mounted() { await this.loadStudents() },
  methods: {
    async loadStudents() { try { const { data } = await studentApi.list(); this.students = data } catch {} },
    async addStudent() {
      if (!this.newStudent.name) return
      try { await studentApi.create(this.newStudent); this.showAdd = false; this.newStudent = { name: '', grade: '', class_name: '' }; await this.loadStudents() } catch {}
    },
  },
}
</script>
<style scoped>
.page { display: flex; flex-direction: column; height: 100%; }
.page-header { display: flex; align-items: center; justify-content: space-between; padding: 16px 24px; background: #fff; border-bottom: 1px solid #e8e8e8; flex-shrink: 0; }
.page-header h2 { font-size: 16px; font-weight: 600; }
.page-body { flex: 1; overflow-y: auto; padding: 20px 24px; }
.primary-btn { padding: 6px 16px; border-radius: 6px; background: #2b5797; color: #fff; border: none; font-size: 13px; cursor: pointer; }
.primary-btn:hover { background: #1e3f6f; }
.cancel-btn { padding: 6px 16px; border-radius: 6px; background: #fff; color: #555; border: 1px solid #d9d9d9; font-size: 13px; cursor: pointer; }
.data-table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.data-table th { background: #fafafa; padding: 10px 16px; text-align: left; font-size: 13px; color: #888; font-weight: 500; border-bottom: 1px solid #f0f0f0; }
.data-table td { padding: 10px 16px; font-size: 14px; border-bottom: 1px solid #f0f0f0; }
.empty { text-align: center; padding: 60px; color: #bbb; font-size: 14px; }
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.3); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal { background: #fff; border-radius: 12px; padding: 24px; width: 400px; }
.modal h3 { font-size: 16px; margin-bottom: 16px; }
.form-group { margin-bottom: 12px; }
.form-group label { display: block; font-size: 13px; color: #888; margin-bottom: 4px; }
.form-group input { width: 100%; padding: 8px 12px; border: 1px solid #d9d9d9; border-radius: 6px; font-size: 14px; outline: none; }
.form-group input:focus { border-color: #2b5797; }
.modal-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }
</style>
