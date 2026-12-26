import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'
import { fileURLToPath } from 'url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))

/**
 * 镜像站内的「战神侃球大数据」移动端入口（H5）
 *
 * 与主站侃球构建的区别：
 *  - base 随 MIRROR_BASE 走：部署在 /<repo>/kanqiu/ 子路径下
 *  - 产物输出到 dist-mirror/kanqiu/，与镜像站同目录，共用 dist-mirror/data/*.json
 *  - 注入真实主站地址，供「我的」页跳转登录 / 工作台
 */
const mirrorBase = process.env.MIRROR_BASE || '/'
const kanqiuBase = mirrorBase.replace(/\/?$/, '/') + 'kanqiu/'

export default defineConfig({
  plugins: [vue()],
  base: kanqiuBase,
  publicDir: false,
  define: {
    __KQ_MAIN_ORIGIN__: JSON.stringify('https://zhansheng-mili.app.workbuddy.host/')
  },
  build: {
    outDir: 'dist-mirror/kanqiu',
    emptyOutDir: true,
    rollupOptions: {
      input: path.resolve(__dirname, 'kanqiu.html')
    }
  }
})
