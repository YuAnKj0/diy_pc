import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/Home.vue'),
    meta: { title: '首页' },
  },
  {
    path: '/components',
    name: 'Components',
    component: () => import('../views/Components.vue'),
    meta: { title: '配件管理' },
  },
  {
    path: '/builder',
    name: 'Builder',
    component: () => import('../views/Builder.vue'),
    meta: { title: 'DIY 装机配置' },
  },
  {
    path: '/builds',
    name: 'Builds',
    component: () => import('../views/Builds.vue'),
    meta: { title: '装机方案' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.afterEach((to) => {
  document.title = `${to.meta.title || ''} - DIY 装机系统`
})

export default router
