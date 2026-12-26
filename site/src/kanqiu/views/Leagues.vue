<template>
  <div class="kq-shell">
    <header class="kq-head">
      <div class="kq-title">联赛画像</div>
      <div class="kq-sub">长期跨赛季统计 · 样本不足 30 场的联赛不展示</div>
    </header>

    <div v-if="loading" class="kq-empty">数据加载中…</div>
    <div v-else-if="error" class="kq-empty">
      <div>{{ error }}</div>
      <button class="kq-retry" @click="reload">重新加载</button>
    </div>
    <template v-else>
      <div class="kq-filters">
        <button
          v-for="s in sorts"
          :key="s.key"
          class="kq-chip"
          :class="{ on: sort === s.key }"
          @click="sort = s.key"
        >{{ s.label }}</button>
      </div>

      <div class="kq-lglist">
        <div v-for="p in visible" :key="p.lg" class="kq-lgcard">
          <div class="kq-lghead">
            <span class="kq-lgname">{{ p.lg }}</span>
            <span class="kq-lgn">{{ p.n }} 场</span>
          </div>
          <div class="kq-lggrid">
            <div><em>场均进球</em><b>{{ p.avgGoals }}</b></div>
            <div><em>主 / 平 / 客</em><b>{{ pct(p.home) }} / {{ pct(p.draw) }} / {{ pct(p.away) }}</b></div>
            <div><em>大 2.5</em><b>{{ pct(p.over25) }}</b></div>
            <div><em>双方进球</em><b>{{ pct(p.btts) }}</b></div>
            <div><em>半场进球占比</em><b>{{ p.htGoalShare == null ? '—' : pct(p.htGoalShare) }}</b></div>
            <div><em>让球赢盘率（主）</em><b>{{ p.atsHome == null ? '—' : pct(p.atsHome) }}</b></div>
          </div>
          <div class="kq-lgbottom">
            <span class="kq-lglab">高频比分</span>
            <span v-for="s in p.topScores" :key="s.s" class="kq-scchip">{{ s.s }} <em>{{ pct(s.p) }}</em></span>
          </div>
        </div>
      </div>

      <div v-if="sorted.length > 12" class="kq-morewrap">
        <button class="kq-chip" @click="showAll = !showAll">
          {{ showAll ? '收起，只看前 12 个联赛' : '展开全部 ' + sorted.length + ' 个联赛' }}
        </button>
      </div>
    </template>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { loadRules, pct } from '../data'

export default {
  name: 'Leagues',
  setup () {
    const loading = ref(true)
    const error = ref('')
    const profiles = ref([])
    const sort = ref('n')
    const showAll = ref(false)
    const sorts = [
      { key: 'n', label: '按样本量' },
      { key: 'avgGoals', label: '按场均进球' },
      { key: 'over25', label: '按大 2.5' },
      { key: 'home', label: '按主胜占比' }
    ]
    const sorted = computed(() => {
      const arr = profiles.value.slice()
      arr.sort((a, b) => (b[sort.value] || 0) - (a[sort.value] || 0))
      return arr
    })
    const visible = computed(() => showAll.value ? sorted.value : sorted.value.slice(0, 12))
    async function load () {
      loading.value = true
      error.value = ''
      try {
        const d = await loadRules()
        profiles.value = d.profiles || []
      } catch (e) {
        error.value = '联赛画像加载失败：' + (e && e.message ? e.message : e)
      } finally {
        loading.value = false
      }
    }
    function reload () { load() }
    onMounted(load)
    return { loading, error, sort, sorts, sorted, visible, showAll, reload, pct }
  }
}
</script>
