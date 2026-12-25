import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'
import { fileURLToPath } from 'url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))

/**
 * 公开镜像站专用构建（只含访客可见层：赛前对照单 + 博客）
 *
 * 与主站构建的区别：
 *  - 入口只有 mirror.html（src/mirror/*），不打包会员模块与后台
 *  - publicDir 指向 public-mirror（由 scripts/export_mirror_data.py 生成），
 *    而不是 public/，因此不会把 historyDB / prematch_probs / 联赛数据等带出去
 *  - 产物输出到 dist-mirror，供 GitHub Pages 部署
 */
export default defineConfig({
  plugins: [vue()],
  base: process.env.MIRROR_BASE || '/',
  publicDir: 'public-mirror',
  build: {
    outDir: 'dist-mirror',
    emptyOutDir: true,
    rollupOptions: {
      input: path.resolve(__dirname, 'mirror.html')
    }
  }
})
