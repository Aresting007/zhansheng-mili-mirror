import { createRouter, createWebHashHistory } from 'vue-router'

/**
 * 公开镜像站路由：只注册访客可见的两个页面。
 * 会员模块（进球模型/比分模型/热度图/数据详情/复盘看板/联赛数据/后台）
 * 不打包、不注册，镜像产物里也不含其数据。
 */
const routes = [
  { path: '/', redirect: '/prematchSheet' },
  { path: '/prematchSheet', name: 'prematchSheet', component: () => import('./MirrorPrematch.vue') },
  { path: '/blog', name: 'blog', component: () => import('./MirrorBlog.vue') },
  { path: '/:pathMatch(.*)*', redirect: '/prematchSheet' }
]

export default createRouter({
  history: createWebHashHistory(),
  routes
})
