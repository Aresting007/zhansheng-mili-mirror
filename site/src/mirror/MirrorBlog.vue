<template>
  <div class="mb-wrap">
    <div v-if="errMsg" class="mb-err">{{ errMsg }}</div>
    <template v-else>
      <div class="mb-head">
        <h2 class="mb-title">赛前分析</h2>
        <p class="mb-sub">公开文章 · 每篇都附当日对照单与赔率口径，读完可在主站看完整模型</p>
      </div>

      <div class="mb-grid">
        <el-card
          v-for="post in posts"
          :key="post.id"
          class="mb-card"
          shadow="hover"
          @click="viewPost(post)"
        >
          <div v-if="post.image_url" class="mb-cover">
            <img :src="post.image_url" alt="文章配图" />
          </div>
          <h3 class="mb-card-title">{{ post.title }}</h3>
          <div class="mb-meta">
            <span>{{ post.author }}</span>
            <span>{{ post.created_at }}</span>
          </div>
          <p class="mb-summary">{{ post.summary }}</p>
          <div class="mb-more">阅读全文 →</div>
        </el-card>
      </div>

      <div v-if="!posts.length" class="mb-empty">暂无公开文章</div>

      <el-dialog v-model="showView" title="文章详情" width="680px">
        <div v-if="viewed">
          <div v-if="viewed.image_url" class="mb-cover mb-cover-dlg">
            <img :src="viewed.image_url" alt="文章配图" />
          </div>
          <h2 class="mb-dlg-title">{{ viewed.title }}</h2>
          <div class="mb-meta mb-dlg-meta">
            <span>{{ viewed.author }}</span>
            <span>{{ viewed.created_at }}</span>
          </div>
          <div class="mb-content" v-html="viewed.html"></div>
          <div class="mb-cta">
            <span>以上为公开的赛前数据解读；完整模型、热度快照与历史复盘需在主站登录后查看</span>
            <a class="mb-cta-btn" :href="MAIN_LOGIN" target="_blank" rel="noopener">登录 / 开通会员</a>
          </div>
        </div>
      </el-dialog>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const BASE = (import.meta.env.BASE_URL || '/').replace(/\/?$/, '/')
const MAIN_LOGIN = 'https://zhansheng-mili.app.workbuddy.host/?sharecode=3ZXBO65PES#/login'

const posts = ref([])
const errMsg = ref('')
const showView = ref(false)
const viewed = ref(null)

function viewPost (post) {
  viewed.value = post
  showView.value = true
}

onMounted(async () => {
  try {
    const res = await fetch(`${BASE}blog.json`, { cache: 'no-cache' })
    if (!res.ok) throw new Error('HTTP ' + res.status)
    const data = await res.json()
    posts.value = Array.isArray(data) ? data : (data.posts || [])
  } catch (e) {
    errMsg.value = '文章加载失败，请稍后重试'
  }
})
</script>

<style scoped>
.mb-wrap { max-width: 1080px; margin: 0 auto; padding: 22px 16px 60px; text-align: left; }
.mb-err { padding: 40px 0; text-align: center; color: #b91c1c; font-size: 14px; }
.mb-head { margin-bottom: 16px; }
.mb-title { margin: 0 0 6px; font-size: 22px; font-weight: 800; color: #0d1117; }
.mb-sub { margin: 0; font-size: 13px; color: #737d8c; }
.mb-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 14px; }
.mb-card {
  border-radius: 16px;
  border: 1px solid #e8eaf2;
  cursor: pointer;
  transition: transform .18s ease, box-shadow .18s ease;
}
.mb-card:hover { transform: translateY(-2px); }
.mb-cover { border-radius: 12px; overflow: hidden; margin-bottom: 10px; }
.mb-cover img { display: block; width: 100%; height: auto; }
.mb-card-title { margin: 0 0 8px; font-size: 15px; line-height: 1.5; font-weight: 700; color: #0d1117; }
.mb-meta { display: flex; gap: 10px; flex-wrap: wrap; font-size: 12px; color: #8a919c; margin-bottom: 8px; }
.mb-summary {
  margin: 0 0 10px;
  font-size: 13px;
  line-height: 1.7;
  color: #3b4453;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.mb-more { font-size: 12.5px; font-weight: 600; color: #6366f1; }
.mb-empty { padding: 40px 0; text-align: center; color: #8a919c; }
.mb-dlg-title { margin: 0 0 6px; font-size: 19px; line-height: 1.5; font-weight: 800; color: #0d1117; }
.mb-dlg-meta { margin-bottom: 12px; }
.mb-content { font-size: 14.5px; line-height: 1.9; color: #1f2937; }
.mb-content :deep(h2) { font-size: 17px; margin: 18px 0 8px; }
.mb-content :deep(h3) { font-size: 15px; margin: 14px 0 6px; }
.mb-content :deep(table) { width: 100%; border-collapse: collapse; margin: 10px 0; font-size: 13px; }
.mb-content :deep(th), .mb-content :deep(td) { border: 1px solid #e5e7eb; padding: 6px 8px; }
.mb-content :deep(img) { max-width: 100%; border-radius: 10px; }
.mb-cta {
  margin-top: 18px;
  padding: 12px 14px;
  border-radius: 12px;
  background: #faf5ee;
  border: 1px solid #eee3d6;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  font-size: 12.5px;
  color: #5c544c;
}
.mb-cta-btn {
  display: inline-flex;
  align-items: center;
  padding: 6px 14px;
  border-radius: 999px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff;
  font-size: 12.5px;
  font-weight: 600;
  text-decoration: none;
  white-space: nowrap;
}
@media (max-width: 640px) {
  .mb-wrap { padding: 14px 12px 40px; }
  .mb-grid { grid-template-columns: 1fr; }
}
</style>
