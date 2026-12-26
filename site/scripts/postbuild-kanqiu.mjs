// 让 /kanqiu/ 目录默认命中 index.html（Vite 多入口构建会保留 kanqiu.html 原名）
import { copyFileSync, existsSync } from 'fs'
import { fileURLToPath } from 'url'
import path from 'path'

const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
// 可传参指定产物目录（镜像站构建为 dist-mirror/kanqiu），默认主站的 dist/kanqiu
const dir = process.argv[2] ? path.resolve(root, process.argv[2]) : path.join(root, 'dist', 'kanqiu')
const src = path.join(dir, 'kanqiu.html')
if (existsSync(src)) {
  copyFileSync(src, path.join(dir, 'index.html'))
  console.log('[kanqiu] index.html 已生成')
} else {
  console.error('[kanqiu] 未找到 ' + src)
  process.exit(1)
}
