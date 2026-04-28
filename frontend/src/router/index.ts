import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/upload',
    },
    {
      path: '/upload',
      component: () => import('@/views/upload/PaperUploadView.vue'),
    },
    {
      path: '/papers',
      component: () => import('@/views/papers/PaperListView.vue'),
    },
    {
      path: '/generate',
      component: () => import('@/views/generate/GenerateView.vue'),
    },
    {
      path: '/history',
      component: () => import('@/views/history/GenerateHistoryView.vue'),
    },
  ],
})

export default router
