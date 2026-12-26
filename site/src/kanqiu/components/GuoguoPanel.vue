<template>
  <div class="ggp">
    <div class="ggp-head">
      <div class="ggp-title">{{ match.home }} <span>VS</span> {{ match.away }}</div>
      <div class="ggp-sub">相似走势历史频率 · 全联赛 · 早于本场 · 最近 {{ k }} 场</div>
    </div>

    <div v-if="!cur" class="ggp-empty">该场暂无相似走势数据（运行 scripts/build_guoguo.py 生成）</div>

    <template v-else>
      <div class="ggp-krow">
        <span class="ggp-klab">匹配样本</span>
        <button
          v-for="n in kOptions" :key="n"
          class="ggp-kbtn" :class="{ on: k === n }"
          @click="k = n"
        >{{ n }} 场</button>
      </div>

      <div class="ggp-tabs">
        <button
          v-for="t in tabs" :key="t.key"
          class="ggp-tab" :class="{ on: tab === t.key }"
          @click="tab = t.key"
        >{{ t.label }}</button>
      </div>

      <!-- 全场 / 半场 / 让球：饼图 + 四格 -->
      <div v-if="tab !== 'other'" class="ggp-pane">
        <div class="ggp-piewrap">
          <svg class="ggp-pie" viewBox="0 0 220 220" role="img" :aria-label="pieLabel">
            <path
              v-for="(s, i) in slices" :key="'p' + i"
              v-show="s.d"
              :d="s.d" :fill="s.color" stroke="#ffffff" stroke-width="2"
            />
            <text
              v-for="(s, i) in slices" :key="'t' + i"
              v-show="s.txt"
              :x="s.lx" :y="s.ly" :fill="s.lfill"
              :font-size="s.fs" font-weight="700" text-anchor="middle" dominant-baseline="central"
            >{{ s.txt }}</text>
          </svg>
        </div>

        <div class="ggp-grid4">
          <div v-for="(p, i) in curPs" :key="i" class="ggp-cell">
            <em><i class="ggp-dot" :style="{ background: colors[i] }"></i>{{ labels[i] }}</em>
            <b class="ggp-num">{{ pc(p) }}</b>
            <span>{{ subOf(i) }}</span>
          </div>
          <div class="ggp-cell ggp-cell-n">
            <em>匹配场次</em>
            <b class="ggp-num ggp-num-dark">{{ cur.k }} 场</b>
            <span class="ggp-picks">首选 <i>{{ labels[curTop[0]] }}</i> · 次选 <i>{{ labels[curTop[1]] }}</i></span>
          </div>
        </div>

        <div class="ggp-cmp">{{ cmpLine }}</div>
      </div>

      <!-- 其他：进球柱 + 三张卡 -->
      <div v-else class="ggp-pane">
        <div class="ggp-bars">
          <div v-for="(p, i) in cur.ttg" :key="i" class="ggp-bcol">
            <div class="ggp-bp">{{ pc(p) }}</div>
            <div class="ggp-bwrap"><i :style="{ height: barH(p) }"></i></div>
            <div class="ggp-bl">{{ i === 7 ? '7+球' : i + '球' }}</div>
          </div>
        </div>

        <div class="ggp-ocard">
          <div class="ggp-oh">半场进球数</div>
          <div class="ggp-orow">
            <span>大于 0.5 球概率：<b>{{ pc(cur.htOver05) }}</b></span>
            <span>小于 0.5 球概率：<b>{{ pc(cur.htUnder05) }}</b></span>
          </div>
        </div>
        <div class="ggp-ocard">
          <div class="ggp-oh">全场进球数</div>
          <div class="ggp-orow">
            <span>首选：<b>{{ gLab(cur.ttgTop[0]) }}</b> 概率：<b>{{ pc(cur.ttg[cur.ttgTop[0]]) }}</b></span>
            <span>次选：<b>{{ gLab(cur.ttgTop[1]) }}</b> 概率：<b>{{ pc(cur.ttg[cur.ttgTop[1]]) }}</b></span>
          </div>
        </div>
        <div class="ggp-ocard">
          <div class="ggp-oh">比分</div>
          <div class="ggp-orow">
            <template v-if="cur.scoreTop[0]">
              <span>首选：<b>{{ cur.scoreTop[0].s }}</b> 概率：<b>{{ pc(cur.scoreTop[0].p) }}</b></span>
            </template>
            <template v-if="cur.scoreTop[1]">
              <span>次选：<b>{{ cur.scoreTop[1].s }}</b> 概率：<b>{{ pc(cur.scoreTop[1].p) }}</b></span>
            </template>
          </div>
        </div>

        <div class="ggp-cmp">{{ cmpLine }}</div>
      </div>

      <div class="ggp-note">
        口径：在 historyDB（全联赛、严格早于本场）按去水概率的 log 欧氏距离取最近 {{ cur.k }} 场，统计其真实比分占比；
        「平均价位」= 这 {{ cur.k }} 场的 1X2 平均赔率。历史频率 ≠ 预测，样本约 ±8~12pp，0% 只说明近邻里没出现。
      </div>
    </template>
  </div>
</template>

<script>
import { ref, computed } from 'vue'

const COLORS = ['#f4511e', '#f5a800', '#2f7df6']
const FT_LAB = ['主胜', '平局', '客胜']
const HH_LAB = ['让胜', '让平', '让负']
const TABS = [
  { key: 'ft', label: '全场胜平负' },
  { key: 'ht', label: '半场胜平负' },
  { key: 'hhad', label: '让球胜平负' },
  { key: 'other', label: '其他' },
]

export default {
  name: 'GuoguoPanel',
  props: {
    match: { type: Object, required: true },
    gg: { type: Object, default: null },
    defaultK: { type: Number, default: 40 },
  },
  setup (props) {
    const tab = ref('ft')
    const k = ref(props.defaultK || 40)
    const kOptions = [20, 40, 60, 100]
    const tabs = TABS
    const colors = COLORS

    const byK = computed(() => (props.gg && props.gg.byK) || {})
    const cur = computed(() => byK.value[String(k.value)] || byK.value['40'] || byK.value[Object.keys(byK.value)[0]] || null)

    function fmt (p) {
      if (p == null || Number.isNaN(Number(p))) return '—'
      const v = Number(p) * 100
      return (Math.abs(v - Math.round(v)) < 0.05 ? String(Math.round(v)) : v.toFixed(1)) + '%'
    }
    function pc (p) { return fmt(p).replace('%', '%') }
    function gLab (i) { return i === 7 ? '7+ 球' : i + ' 球' }
    function barH (p) {
      const arr = (cur.value && cur.value.ttg) || [0]
      const mx = Math.max.apply(null, arr.concat([0.01]))
      return Math.max(3, Math.round((p / mx) * 62)) + 'px'
    }

    const labels = computed(() => (tab.value === 'hhad' ? HH_LAB : FT_LAB))
    const curPs = computed(() => {
      if (!cur.value) return [0, 0, 0]
      if (tab.value === 'ft') return cur.value.ft
      if (tab.value === 'ht') return cur.value.ht
      return cur.value.hhad
    })
    const curTop = computed(() => {
      if (!cur.value) return [0, 1]
      if (tab.value === 'ft') return cur.value.ftTop
      if (tab.value === 'ht') return cur.value.htTop
      return cur.value.hhadTop
    })

    function subOf (i) {
      if (!cur.value) return ''
      if (tab.value === 'ft') {
        const a = cur.value.avgOdds || []
        return '平均价位 ' + (a[i] != null ? a[i] : '—')
      }
      if (tab.value === 'ht') return '半场历史频率'
      const ln = cur.value.line
      const t = (ln != null && ln > 0 ? '+' : '') + (ln != null ? ln : -1)
      return '让球线 ' + t + ' 重算'
    }

    const slices = computed(() => {
      const ps = curPs.value || [0, 0, 0]
      const total = ps.reduce((a, b) => a + (b || 0), 0) || 1
      const cx = 110
      const cy = 110
      const r = 92
      let a0 = -Math.PI / 2
      const out = []
      for (let i = 0; i < ps.length; i++) {
        const p = ps[i] || 0
        const frac = p / total
        const ang = frac * Math.PI * 2
        const a1 = a0 + ang
        const mid = (a0 + a1) / 2
        let d = ''
        if (frac >= 0.9999) {
          d = 'M ' + cx + ' ' + (cy - r) + ' A ' + r + ' ' + r + ' 0 1 1 ' + cx + ' ' + (cy + r) +
            ' A ' + r + ' ' + r + ' 0 1 1 ' + cx + ' ' + (cy - r) + ' Z'
        } else if (frac > 0.0001) {
          const x0 = cx + r * Math.cos(a0)
          const y0 = cy + r * Math.sin(a0)
          const x1 = cx + r * Math.cos(a1)
          const y1 = cy + r * Math.sin(a1)
          const large = ang > Math.PI ? 1 : 0
          d = 'M ' + cx + ' ' + cy + ' L ' + x0.toFixed(1) + ' ' + y0.toFixed(1) +
            ' A ' + r + ' ' + r + ' 0 ' + large + ' 1 ' + x1.toFixed(1) + ' ' + y1.toFixed(1) + ' Z'
        }
        const inside = frac >= 0.16
        const rr = inside ? r * 0.62 : r * 1.12
        out.push({
          d,
          color: COLORS[i],
          lx: +(cx + rr * Math.cos(mid)).toFixed(1),
          ly: +(cy + rr * Math.sin(mid)).toFixed(1),
          txt: frac > 0.0001 ? fmt(p) : '',
          lfill: inside ? '#ffffff' : COLORS[i],
          fs: inside ? 15 : 12,
        })
        a0 = a1
      }
      return out
    })

    const m = computed(() => props.match || {})
    function joinP (arr) {
      return (arr || []).slice(0, 3).map(fmt).join(' / ')
    }
    const cmpLine = computed(() => {
      const mm = m.value
      if (tab.value === 'ft') {
        const had = mm.had ? ' · 市场去水 ' + joinP(mm.had.map(x => x)) : ''
        return '统一模型对照：' + joinP(mm.ft1x2) + had
      }
      if (tab.value === 'ht') return '统一模型对照：' + joinP(mm.ht1x2)
      if (tab.value === 'hhad') return mm.hhadProbs ? '统一模型对照：' + joinP(mm.hhadProbs) : ''
      const top = (mm.ttg && mm.ttgTop) ? gLab(mm.ttgTop[0]) + ' ' + fmt(mm.ttg[mm.ttgTop[0]]) : '—'
      const sc = (mm.scoreTop && mm.scoreTop[0]) ? mm.scoreTop[0].s + ' ' + fmt(mm.scoreTop[0].p) : '—'
      return '统一模型对照：总进球首选 ' + top + ' · 半场 >0.5 ' + fmt(mm.htOver05) + ' · 比分首选 ' + sc
    })
    const pieLabel = computed(() => {
      const lab = labels.value
      const ps = curPs.value || []
      return lab.map((l, i) => l + ' ' + fmt(ps[i])).join('，') + '，匹配 ' + (cur.value ? cur.value.k : 0) + ' 场'
    })

    return {
      tab, k, kOptions, tabs, colors, cur,
      labels, curPs, curTop, slices, cmpLine, pieLabel,
      pc, gLab, barH, subOf,
    }
  },
}
</script>

<style scoped>
.ggp {
  background: #fff;
  border: 1px solid #e9ecf1;
  border-radius: 14px;
  padding: 13px 12px 11px;
  color: #1f2430;
  font-family: var(--kq-font, "Inter", "PingFang SC", "Microsoft YaHei", system-ui, sans-serif);
  text-shadow: none;
}
.ggp-head { text-align: center; margin-bottom: 6px; }
.ggp-title { font-size: 18px; font-weight: 800; color: #f26b1d; letter-spacing: .3px; line-height: 1.35; }
.ggp-title span { font-size: 12px; font-weight: 700; color: #f7a768; margin: 0 1px; }
.ggp-sub { font-size: 11px; color: #8a93a3; margin-top: 3px; }

.ggp-empty { padding: 18px 0; text-align: center; font-size: 12.5px; color: #8a93a3; }

.ggp-krow { display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: 5px; margin: 8px 0 4px; }
.ggp-klab { font-size: 11px; color: #8a93a3; margin-right: 2px; }
.ggp-kbtn {
  border: 1px solid #e3e7ee; background: #f7f8fa; color: #6b7383;
  font-size: 11px; font-weight: 600; padding: 3px 9px; border-radius: 999px; cursor: pointer;
}
.ggp-kbtn.on { background: #fff3ea; border-color: #f7c9a3; color: #d95f14; font-weight: 700; }

.ggp-tabs { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 2px; margin: 6px 0 2px; }
.ggp-tab {
  position: relative; border: 0; background: transparent; cursor: pointer;
  font-size: 12.5px; color: #7a8494; padding: 9px 0 10px; font-weight: 500; white-space: nowrap;
}
.ggp-tab.on { color: #f26b1d; font-weight: 800; }
.ggp-tab.on::after {
  content: ''; position: absolute; left: 50%; bottom: 3px; transform: translateX(-50%);
  width: 30px; height: 2.5px; border-radius: 2px; background: #f26b1d;
}

.ggp-pane { padding-top: 4px; }
.ggp-piewrap { display: flex; justify-content: center; padding: 4px 0 12px; }
.ggp-pie { width: 208px; height: 208px; display: block; overflow: visible; }

.ggp-grid4 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px; }
.ggp-cell {
  background: #f6f7f9; border-radius: 10px; padding: 10px 12px 9px; min-width: 0;
  display: flex; flex-direction: column; gap: 1px;
}
.ggp-cell em {
  font-style: normal; font-size: 11.5px; color: #6b7383; display: flex; align-items: center; gap: 5px;
}
.ggp-dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; flex: 0 0 auto; }
.ggp-num { font-size: 21px; font-weight: 800; color: #f26b1d; line-height: 1.25; letter-spacing: .2px; }
.ggp-num-dark { color: #1f2430; }
.ggp-cell > span { font-size: 11px; color: #8a93a3; line-height: 1.45; }
.ggp-picks i { font-style: normal; font-weight: 700; color: #1f2430; }

.ggp-cmp {
  margin-top: 10px; background: #fff7ef; border: 1px dashed #f5c39c; border-radius: 8px;
  padding: 7px 10px; font-size: 11.5px; color: #8a5a2f; line-height: 1.6;
}

.ggp-bars { display: grid; grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 3px; padding: 8px 0 4px; }
.ggp-bcol { display: flex; flex-direction: column; align-items: center; gap: 2px; min-width: 0; }
.ggp-bp { font-size: 10px; font-weight: 700; color: #4b5563; white-space: nowrap; }
.ggp-bwrap { height: 62px; width: 100%; display: flex; align-items: flex-end; justify-content: center; }
.ggp-bwrap i { display: block; width: 58%; max-width: 16px; border-radius: 3px 3px 0 0; background: #ff8f2d; }
.ggp-bl { font-size: 10px; color: #8a93a3; white-space: nowrap; }

.ggp-ocard {
  background: #f6f7f9; border-left: 3px solid #f4511e; border-radius: 6px;
  padding: 9px 11px; margin-top: 8px;
}
.ggp-oh { font-size: 13px; font-weight: 700; color: #1f2430; margin-bottom: 4px; }
.ggp-orow { display: flex; flex-wrap: wrap; gap: 3px 16px; font-size: 12px; color: #4b5563; line-height: 1.6; }
.ggp-orow b { color: #1f2430; font-weight: 700; }

.ggp-note {
  margin-top: 10px; padding-top: 8px; border-top: 1px dashed #e5e8ee;
  font-size: 10.5px; color: #9aa2b1; line-height: 1.65;
}

@media (max-width: 380px) {
  .ggp-pie { width: 186px; height: 186px; }
  .ggp-tab { font-size: 11.5px; }
  .ggp-num { font-size: 19px; }
}
</style>
