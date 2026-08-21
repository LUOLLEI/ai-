import { createRouter, createWebHashHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import AiChatView from '@/views/AiChatView.vue'
import DashboardView from '@/views/DashboardView.vue'
import HelpView from '@/views/HelpView.vue'
import SettingsView from '@/views/SettingsView.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', name: 'home', component: HomeView, meta: { title: '错题集' } },
    {
      path: '/ai',
      name: 'ai',
      component: AiChatView,
      meta: { title: 'AI 答疑' },
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: DashboardView,
      meta: { title: '数据看板' },
    },
    {
      path: '/help',
      name: 'help',
      component: HelpView,
      meta: { title: '帮助' },
    },
    {
      path: '/settings',
      name: 'settings',
      component: SettingsView,
      meta: { title: '模型设置' },
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.afterEach((to) => {
  document.title = `${String(to.meta.title ?? '')} · Recall`
})

export default router
