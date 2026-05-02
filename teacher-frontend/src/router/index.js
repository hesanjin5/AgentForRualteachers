import { createRouter, createWebHistory } from 'vue-router'
import ChatView from '../views/ChatView.vue'
import StudentsView from '../views/StudentsView.vue'
import AnalysisView from '../views/AnalysisView.vue'
import LessonView from '../views/LessonView.vue'

const routes = [
  { path: '/', component: ChatView },
  { path: '/students', component: StudentsView },
  { path: '/analysis', component: AnalysisView },
  { path: '/lesson', component: LessonView },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
