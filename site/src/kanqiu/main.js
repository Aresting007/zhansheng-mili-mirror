import { createApp } from 'vue'
import { createRouter, createWebHashHistory } from 'vue-router'
import KanqiuApp from './KanqiuApp.vue'
import MatchList from './views/MatchList.vue'
import MatchDetail from './views/MatchDetail.vue'
import Leagues from './views/Leagues.vue'
import Me from './views/Me.vue'
import './kanqiu.css'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', name: 'matches', component: MatchList },
    { path: '/match/:mid', name: 'match', component: MatchDetail },
    { path: '/leagues', name: 'leagues', component: Leagues },
    { path: '/me', name: 'me', component: Me },
    { path: '/:pathMatch(.*)*', redirect: '/' }
  ],
  scrollBehavior () {
    return { top: 0 }
  }
})

createApp(KanqiuApp).use(router).mount('#app')
