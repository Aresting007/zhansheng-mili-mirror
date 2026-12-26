<template>
  <div class="kq-shell">
    <header class="kq-head">
      <div class="kq-title">战神侃球大数据</div>
      <div class="kq-sub">统一模型 · 全部场次同一套参数</div>
    </header>

    <div class="kq-daynav">
      <button class="kq-daybtn prev" :disabled="!hasPrev || !day" @click="prevDay">上一天</button>
      <div class="kq-daycenter"><b>{{ day || '加载中' }}</b><span v-if="day">比赛</span></div>
      <button class="kq-daybtn next" :disabled="!hasNext || !day" @click="nextDay">下一天</button>
    </div>

    <div v-if="loading" class="kq-empty">数据加载中…</div>
    <div v-else-if="error" class="kq-empty">
      <div>{{ error }}</div>
      <button class="kq-retry" @click="reload">重新加载</button>
    </div>
    <template v-else>
      <div class="kq-toolsline">
        <span>{{ day }} 共 {{ list.length }} 场 · 点卡片看六项盘口</span>
        <span v-if="uni" class="kq-ver">模型更新 {{ fmtTime(uni.builtAt).slice(5) }}</span>
      </div>

      <div v-if="!list.length" class="kq-empty">该日暂无比赛</div>
      <div class="kq-cards">
        <button
          v-for="(m, mi) in list"
          :key="m.mid"
          class="kq-card"
          :class="'gc' + (mi % 5)"
          @click="openMatch(m)"
        >
          <div class="kq-r1">
            <span class="kq-num">{{ shortNum(m.num) }}</span>
            <span class="kq-time">{{ (day || '').slice(5) }} {{ (m.time || '').slice(0, 5) }}</span>
            <span class="kq-lg">{{ m.league }}</span>
          </div>
          <div class="kq-r2">
            <span class="kq-home">{{ m.home }}</span>
            <span class="kq-vs">VS</span>
            <span class="kq-away">{{ m.away }}</span>
          </div>
          <div class="kq-quick">
            <span>全场 <b>{{ FT_LAB[m.ftTop[0]] }}</b> {{ pct(m.ft1x2[m.ftTop[0]]) }}</span>
            <span>半场 <b>{{ FT_LAB[m.htTop[0]] }}</b> {{ pct(m.ht1x2[m.htTop[0]]) }}</span>
            <span v-if="m.hhadProbs">让球 <b>{{ HH_LAB[m.hhadTop[0]] }}</b> {{ pct(m.hhadProbs[m.hhadTop[0]]) }}</span>
            <span>进球 <b>{{ m.ttgTop[0] === 7 ? '7+' : m.ttgTop[0] }} 球</b> {{ pct(m.ttg[m.ttgTop[0]]) }}</span>
            <span>比分 <b>{{ m.scoreTop[0].s }}</b> {{ pct(m.scoreTop[0].p) }}</span>
          </div>
          <div class="kq-footrow">
            <span class="kq-src" :class="{ crs: m.src === 'crs_implied' }">{{ srcLabel(m.src) }}</span>
            <span class="kq-more">查看详情 ›</span>
          </div>
        </button>
      </div>
    </template>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { loadUnified, pct, shortNum, srcLabel, fmtTime, defaultDay, FT_LAB, HH_LAB } from '../data'

export default {
  name: 'MatchList',
  setup () {
    const route = useRoute()
    const router = useRouter()
    const uni = ref(null)
    const loading = ref(true)
    const error = ref('')

    const days = computed(() => uni.value ? Object.keys(uni.value.days || {}).sort().reverse() : [])
    const day = computed(() => {
      const q = route.query.day
      if (q && days.value.includes(String(q))) return String(q)
      return defaultDay(days.value)
    })
    const idx = computed(() => days.value.indexOf(day.value))
    const hasPrev = computed(() => idx.value >= 0 && idx.value < days.value.length - 1)
    const hasNext = computed(() => idx.value > 0)
    const list = computed(() => (uni.value && day.value) ? (uni.value.days[day.value] || []) : [])

    function setDay (d) {
      router.replace({ path: '/', query: { day: d } })
    }
    function prevDay () {
      if (idx.value < days.value.length - 1) setDay(days.value[idx.value + 1])
    }
    function nextDay () {
      if (idx.value > 0) setDay(days.value[idx.value - 1])
    }
    function openMatch (m) {
      router.push({ path: '/match/' + m.mid, query: { day: day.value } })
    }
    async function load () {
      loading.value = true
      error.value = ''
      try {
        uni.value = await loadUnified()
      } catch (e) {
        error.value = '数据加载失败：' + (e && e.message ? e.message : e)
      } finally {
        loading.value = false
      }
    }
    function reload () {
      uni.value = null
      load()
    }
    onMounted(load)
    // 有数据后把默认日期写进地址栏，便于从详情返回时保持当天
    watch([uni, day], () => {
      if (uni.value && day.value && !route.query.day) {
        router.replace({ path: '/', query: { day: day.value } })
      }
    })
    function pctOf (v) { return pct(v) }
    return {
      uni, loading, error, day, list, hasPrev, hasNext, prevDay, nextDay, openMatch, reload,
      pct: pctOf, shortNum, srcLabel, fmtTime, FT_LAB, HH_LAB
    }
  }
}
</script>
