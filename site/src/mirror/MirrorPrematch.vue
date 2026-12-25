<template>
  <div class="ps-shell">
    <div class="ps-bar">
      <div class="ps-bar-left">
        <span class="ps-bar-title">赛前对照单</span>
        <el-select v-model="selectedDate" size="small" style="width: 178px" placeholder="选择日期">
          <el-option
            v-for="d in dates" :key="d"
            :label="d + ' · ' + (counts[d] || 0) + ' 场'"
            :value="d"
          />
        </el-select>
      </div>
      <div class="ps-bar-right">
        <span class="ps-chip">销售日 {{ date || '—' }}</span>
        <span class="ps-chip">市场隐含 / 模型对照 / 热度观察 · 非投注建议</span>
      </div>
    </div>

    <div v-if="date" class="ps-frame-wrap">
      <div v-if="!frameReady" class="ps-loading">对照单加载中…</div>
      <iframe
        class="ps-frame"
        :key="date"
        :src="frameSrc"
        title="赛前对照单"
        @load="frameReady = true"
      ></iframe>
    </div>
    <div v-else class="ps-gate">
      <div class="ps-gate-card">
        <div class="ps-gate-title">暂无已生成的赛前对照单</div>
        <div class="ps-gate-sub">数据更新后本页会自动刷新，请稍后再来。</div>
      </div>
    </div>

    <div class="ps-cta">
      <span>以上为公开的当日对照；完整模型、热度快照与历史复盘需在主站登录后查看</span>
      <a class="ps-cta-btn" :href="MAIN_LOGIN" target="_blank" rel="noopener">登录 / 开通会员</a>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const BASE = (import.meta.env.BASE_URL || '/').replace(/\/?$/, '/')
const MAIN_LOGIN = 'https://zhansheng-mili.app.workbuddy.host/?sharecode=3ZXBO65PES#/login'

const route = useRoute()
const router = useRouter()
const dates = ref([])
const counts = ref({})
const frameReady = ref(false)

const date = computed(() => {
  const q = String(route.query.date || '')
  if (q && dates.value.includes(q)) return q
  return dates.value[0] || ''
})
const frameSrc = computed(() => date.value ? `${BASE}prematch/${date.value}.html` : '')
const selectedDate = computed({
  get: () => date.value,
  set: (d) => pick(d)
})

function pick (d) {
  frameReady.value = false
  router.replace({ path: '/prematchSheet', query: { date: d } })
}

onMounted(async () => {
  try {
    const res = await fetch(`${BASE}prematch/manifest.json`, { cache: 'no-cache' })
    if (res.ok) {
      const data = await res.json()
      if (Array.isArray(data.dates)) dates.value = data.dates
      if (data.counts && typeof data.counts === 'object') counts.value = data.counts
    }
  } catch (e) {
    // 保持空列表，显示无数据占位
  }
})
</script>

<style scoped>
.ps-shell {
  height: calc(100vh - 60px);
  min-height: 560px;
  display: flex;
  flex-direction: column;
  background: #f5f5f8;
  text-align: left;
}
.ps-bar {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
  padding: 8px 16px;
  background: #ffffff;
  border-bottom: 1px solid #e8eaf2;
}
.ps-bar-left { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; }
.ps-bar-title { font-size: 14px; font-weight: 800; color: #0d1117; margin-right: 4px; }
.ps-bar-right { display: flex; align-items: center; flex-wrap: wrap; gap: 6px; }
.ps-chip {
  font-size: 11.5px;
  color: #475569;
  background: #f1f2f8;
  border-radius: 6px;
  padding: 2px 8px;
}
.ps-frame-wrap { position: relative; flex: 1 1 auto; min-height: 0; }
.ps-frame { display: block; width: 100%; height: 100%; border: 0; background: #f5f5f8; }
.ps-loading {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  color: #64748b;
  background: #f5f5f8;
  z-index: 1;
}
.ps-gate {
  flex: 1 1 auto;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}
.ps-gate-card {
  background: #fff;
  border: 1px solid #e8eaf2;
  border-radius: 14px;
  padding: 26px 34px;
  text-align: center;
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03), 0 10px 28px -18px rgba(15, 23, 42, 0.22);
}
.ps-gate-title { font-size: 15px; font-weight: 700; color: #0d1117; margin-bottom: 10px; }
.ps-gate-sub { font-size: 12.5px; color: #64748b; }
.ps-cta {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  padding: 10px 16px;
  background: #faf5ee;
  border-top: 1px solid #eee3d6;
  font-size: 12.5px;
  color: #5c544c;
}
.ps-cta-btn {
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
@media (max-width: 768px) {
  .ps-bar { padding: 6px 10px; }
  .ps-bar-right { display: none; }
  .ps-bar-title { font-size: 13px; }
}
</style>
