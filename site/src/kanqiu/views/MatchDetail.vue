<template>
  <div class="kq-shell kq-detail">
    <div class="kq-dtop">
      <button class="kq-back" aria-label="返回" @click="goBack">‹</button>
      <div class="kq-dtitle">比赛详情</div>
      <span class="kq-dtop-r">{{ m ? shortNum(m.num) : '' }}</span>
    </div>

    <div v-if="loading" class="kq-empty">数据加载中…</div>
    <div v-else-if="error" class="kq-empty">
      <div>{{ error }}</div>
      <button class="kq-retry" @click="router.replace('/')">返回比赛列表</button>
    </div>

    <template v-else-if="m">
      <div class="kq-hero" :class="'gc' + colorIdx(m.league)">
        <div class="kq-hero-r1">
          <span>{{ m.league }}</span>
          <span>{{ day.slice(5) }} {{ (m.time || '').slice(0, 5) }}</span>
        </div>
        <div class="kq-hero-r2">
          <b>{{ m.home }}</b>
          <span>VS</span>
          <b>{{ m.away }}</b>
        </div>
        <div class="kq-hero-tags">
          <span class="kq-src" :class="{ crs: m.src === 'crs_implied' }">{{ srcLabel(m.src) }}</span>
          <span class="kq-src">期望 {{ expGoals.toFixed(2) }} 球</span>
          <span v-if="m.result" class="kq-src">赛果 {{ m.result }}</span>
        </div>
      </div>

      <div class="kq-viewsw">
        <button class="kq-vbtn" :class="{ on: view === 'model' }" @click="view = 'model'">统一模型</button>
        <button class="kq-vbtn" :class="{ on: view === 'guoguo' }" @click="view = 'guoguo'">历史频率 · 国国式</button>
      </div>

      <template v-if="view === 'guoguo'">
        <GuoguoPanel :match="m" :gg="gg" />
        <p class="kq-disclaimer">
          以上为相似价位历史比赛的赛果频率统计（非模型概率、非市场去水），仅作数据对照，不构成投注建议、金额或命中承诺。
        </p>
      </template>

      <template v-else>
      <section class="kq-sec">
        <h3 class="kq-sh">全场胜平负 <span>赔率去水 → 反解 λ → 矩阵</span></h3>
        <div class="kq-grid3">
          <div v-for="(p, i) in m.ft1x2" :key="i" class="kq-cell" :class="{ best: m.ftTop[0] === i, second: m.ftTop[1] === i }">
            <div class="kq-ctag">
              <span v-if="m.ftTop[0] === i" class="kq-tag first">首选</span>
              <span v-else-if="m.ftTop[1] === i" class="kq-tag second">次选</span>
            </div>
            <div class="kq-cl">{{ FT_LAB[i] }}</div>
            <div class="kq-cp">{{ pct(p) }}</div>
            <div class="kq-cbar"><i :style="{ width: barW(p) }"></i></div>
          </div>
        </div>
      </section>

      <section class="kq-sec">
        <h3 class="kq-sh">半场胜平负 <span>半场 λ = 全场 λ × {{ pct(htShare) }}</span></h3>
        <div class="kq-grid3">
          <div v-for="(p, i) in m.ht1x2" :key="i" class="kq-cell" :class="{ best: m.htTop[0] === i, second: m.htTop[1] === i }">
            <div class="kq-ctag">
              <span v-if="m.htTop[0] === i" class="kq-tag first">首选</span>
              <span v-else-if="m.htTop[1] === i" class="kq-tag second">次选</span>
            </div>
            <div class="kq-cl">{{ FT_LAB[i] }}</div>
            <div class="kq-cp">{{ pct(p) }}</div>
            <div class="kq-cbar"><i :style="{ width: barW(p) }"></i></div>
          </div>
        </div>
      </section>

      <section v-if="m.hhadProbs" class="kq-sec">
        <h3 class="kq-sh">
          让球胜平负
          <span v-if="m.hhad && m.hhad.line != null">主队 {{ m.hhad.line > 0 ? '+' : '' }}{{ m.hhad.line }} · 同一张全场矩阵判定</span>
          <span v-else>同一张全场矩阵判定</span>
        </h3>
        <div class="kq-grid3">
          <div v-for="(p, i) in m.hhadProbs" :key="i" class="kq-cell" :class="{ best: m.hhadTop[0] === i, second: m.hhadTop[1] === i }">
            <div class="kq-ctag">
              <span v-if="m.hhadTop[0] === i" class="kq-tag first">首选</span>
              <span v-else-if="m.hhadTop[1] === i" class="kq-tag second">次选</span>
            </div>
            <div class="kq-cl">{{ HH_LAB[i] }}</div>
            <div class="kq-cp">{{ pct(p) }}</div>
            <div class="kq-cbar"><i :style="{ width: barW(p) }"></i></div>
          </div>
        </div>
        <div v-if="m.hhad && m.hhad.odds" class="kq-oddsline">
          让球赔率：让胜 {{ m.hhad.odds[0] }} · 让平 {{ m.hhad.odds[1] }} · 让负 {{ m.hhad.odds[2] }}
        </div>
      </section>

      <section class="kq-sec">
        <h3 class="kq-sh">总进球 0 ~ 7+ <span>期望 {{ expGoals.toFixed(2) }} 球</span></h3>
        <div class="kq-goals">
          <div v-for="(p, i) in m.ttg" :key="i" class="kq-gcol" :class="{ best: m.ttgTop[0] === i, second: m.ttgTop[1] === i }">
            <div class="kq-gp">{{ pct(p) }}</div>
            <div class="kq-gwrap"><i :style="{ height: goalH(p) }"></i></div>
            <div class="kq-gl">{{ i === 7 ? '7+球' : i + '球' }}</div>
          </div>
        </div>
        <div class="kq-htline">半场进球：大于 0.5 球 <b>{{ pct(m.htOver05) }}</b> · 小于 0.5 球 <b>{{ pct(m.htUnder05) }}</b></div>
      </section>

      <section class="kq-sec">
        <h3 class="kq-sh">比分 Top3 <span>全场矩阵降序</span></h3>
        <div class="kq-scores">
          <div v-for="(s, i) in m.scoreTop" :key="s.s" class="kq-sc" :class="{ best: i === 0 }">
            <b>{{ s.s }}</b><em>{{ pct(s.p) }}</em>
            <span v-if="i === 0" class="kq-tag first">首选</span>
            <span v-else-if="i === 1" class="kq-tag second">次选</span>
          </div>
        </div>
      </section>

      <section class="kq-sec kq-param">
        <h3 class="kq-sh">参数与口径</h3>
        <div class="kq-pgrid">
          <div><em>λ主</em><b>{{ m.lambda[0].toFixed(2) }}</b></div>
          <div><em>λ客</em><b>{{ m.lambda[1].toFixed(2) }}</b></div>
          <div><em>ρ 低比分修正</em><b>{{ model.rho }}</b></div>
          <div><em>半场进球占比</em><b>{{ pct(htShare) }}</b></div>
          <div><em>期望总进球</em><b>{{ expGoals.toFixed(2) }}</b></div>
          <div><em>赔率来源</em><b>{{ srcLabel(m.src) }}</b></div>
        </div>
        <ol class="kq-steps">
          <li>市场赔率去水，得到胜平负与让球的市场概率；</li>
          <li>按拟合系数把市场概率反解成双方进球期望 λ主、λ客；</li>
          <li>用 Dixon-Coles 生成全场比分矩阵，半场用 λ × {{ pct(htShare) }} 生成半场矩阵；</li>
          <li>六个盘口都从同一张矩阵累加得到，任何一场口径一致。</li>
        </ol>
        <div v-if="m.had" class="kq-hadline">胜平负去水：主 {{ pct(m.had[0]) }} / 平 {{ pct(m.had[1]) }} / 客 {{ pct(m.had[2]) }}</div>
        <div v-if="m.lambdaMkt" class="kq-hadline">仅由赔率反解的 λ：主 {{ m.lambdaMkt[0].toFixed(2) }} · 客 {{ m.lambdaMkt[1].toFixed(2) }}</div>
      </section>

      <p class="kq-disclaimer">
        以上概率为模型计算与市场赔率去水的统计结果，仅作数据参考，不构成投注建议、金额或命中承诺。历史回测不代表未来。
      </p>
      </template>
    </template>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { loadUnified, loadGuoguo, findMatch, pct, shortNum, colorIdx, srcLabel, FT_LAB, HH_LAB } from '../data'
import GuoguoPanel from '../components/GuoguoPanel.vue'

export default {
  name: 'MatchDetail',
  components: { GuoguoPanel },
  setup () {
    const route = useRoute()
    const router = useRouter()
    const uni = ref(null)
    const ggAll = ref(null)
    const view = ref('model')
    const loading = ref(true)
    const error = ref('')

    const found = computed(() => {
      if (!uni.value) return null
      const q = route.query.day
      // 优先在来源日里找，避免同一 mid 跨日冲突
      if (q && uni.value.days && uni.value.days[q]) {
        const hit = (uni.value.days[q] || []).find(x => String(x.mid) === String(route.params.mid))
        if (hit) return { match: hit, day: String(q) }
      }
      return findMatch(uni.value, route.params.mid)
    })
    const m = computed(() => found.value ? found.value.match : null)
    const gg = computed(() => {
      if (!m.value || !ggAll.value || !ggAll.value.matches) return null
      return ggAll.value.matches[String(m.value.mid)] || null
    })
    const day = computed(() => found.value ? found.value.day : '')
    const model = computed(() => (uni.value && uni.value.model) || { rho: '-', htShare: 0.45 })
    const htShare = computed(() => model.value.htShare || 0.45)
    const expGoals = computed(() => {
      if (!m.value || !m.value.ttg) return 0
      return m.value.ttg.reduce((s, p, i) => s + p * i, 0)
    })
    const gmax = computed(() => {
      const arr = (m.value && m.value.ttg) || [0]
      return Math.max.apply(null, arr.concat([0.01]))
    })

    function barW (p) { return Math.max(2, Math.round((p || 0) * 100)) + '%' }
    function goalH (p) { return Math.max(4, Math.round((p / gmax.value) * 48)) + 'px' }

    function goBack () {
      if (window.history.state && window.history.state.back) router.back()
      else router.replace({ path: '/', query: day.value ? { day: day.value } : {} })
    }

    onMounted(async () => {
      try {
        const [u, g] = await Promise.all([
          loadUnified(),
          loadGuoguo().catch(() => null),
        ])
        uni.value = u
        ggAll.value = g
        if (!found.value) error.value = '没有找到这场比赛（可能数据已更新），请返回列表重选。'
      } catch (e) {
        error.value = '数据加载失败：' + (e && e.message ? e.message : e)
      } finally {
        loading.value = false
      }
    })

    return {
      router, loading, error, m, gg, view, day, model, htShare, expGoals,
      pct, shortNum, colorIdx, srcLabel, FT_LAB, HH_LAB, barW, goalH, goBack
    }
  }
}
</script>
