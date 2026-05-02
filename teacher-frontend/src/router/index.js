import { createRouter, createWebHistory } from 'vue-router'
import ChatView from '../views/ChatView.vue'
import StudentsView from '../views/StudentsView.vue'
import AnalysisView from '../views/AnalysisView.vue'
import LessonView from '../views/LessonView.vue'

const routes = [
  { path: '/', name: 'Chat', component: ChatView },
  { path: '/students', name: 'Students', component: StudentsView },
  { path: '/analysis', name: 'Analysis', component: AnalysisView },
  { path: '/lesson', name: 'Lesson', component: LessonView },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
