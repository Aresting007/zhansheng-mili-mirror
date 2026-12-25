import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import './mirror.css'
import MirrorApp from './MirrorApp.vue'
import router from './router'

createApp(MirrorApp).use(ElementPlus).use(router).mount('#app')
