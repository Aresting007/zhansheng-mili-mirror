<template>
  <div class="kq-shell">
    <header class="kq-head">
      <div class="kq-title">我的</div>
      <div class="kq-sub">战神侃球大数据 · 移动版</div>
    </header>

    <section class="kq-card-white kq-brand">
      <div class="kq-brand-name">战神侃球大数据</div>
      <p class="kq-brand-desc">
        全部比赛用同一套参数：市场赔率去水 → 反解双方进球期望 λ → Dixon-Coles 比分矩阵，
        再统一推出全场、半场、让球、总进球、半场进球、比分六个盘口。
      </p>
      <div class="kq-links">
        <a class="kq-linkbtn primary" :href="mainLogin">前往主站登录 / 使用完整功能</a>
        <a class="kq-linkbtn" :href="mainHome">打开主站工作台</a>
      </div>
      <div v-if="uni" class="kq-built">数据更新：{{ fmtTime(uni.builtAt) }} · 覆盖 {{ uni.coverage.matches }} 场 / {{ uni.coverage.days }} 天</div>
    </section>

    <section v-if="bt" class="kq-card-white">
      <h3 class="kq-sh">样本外回测 <span>训练 {{ split.trainN }} 场（至 {{ split.trainEnd }}）→ 测试 {{ split.testN }} 场（{{ split.testStart }} 起）</span></h3>
      <div class="kq-btlist">
        <div><em>全场胜平负</em><b>LogLoss {{ bt.ft1x2.ll }}</b><span>市场去水 {{ bt.ft1x2.mktLL }} · 首选命中 {{ pct(bt.ft1x2.hit1) }}（市场 {{ pct(bt.ft1x2.mktHit1) }}）</span></div>
        <div><em>半场胜平负</em><b>首选命中 {{ pct(bt.ht1x2.hit1) }}</b><span>前二 {{ pct(bt.ht1x2.hit2) }} · LogLoss {{ bt.ht1x2.ll }}</span></div>
        <div><em>让球 -1</em><b>首选命中 {{ pct(bt.hhad.hit1) }}</b><span>前二 {{ pct(bt.hhad.hit2) }} · LogLoss {{ bt.hhad.ll }}</span></div>
        <div><em>总进球 0~7+</em><b>首选命中 {{ pct(bt.ttg.hit1) }}</b><span>前二 {{ pct(bt.ttg.hit2) }} · 期望 {{ bt.ttg.expMean }} 球（实际 {{ bt.ttg.actMean }}）</span></div>
        <div><em>半场 &gt;0.5 球</em><b>判对率 {{ pct(bt.ht05.acc) }}</b><span>实际有球 {{ pct(bt.ht05.actualOver) }}</span></div>
        <div><em>比分 Top3</em><b>首选命中 {{ pct(bt.score.hit1) }}</b><span>次选 {{ pct(bt.score.hit2) }} · 第三 {{ pct(bt.score.hit3) }}</span></div>
      </div>
    </section>

    <section class="kq-card-white">
      <h3 class="kq-sh">数据与免责声明</h3>
      <p class="kq-note">
        本页所有概率均为公开赔率的去水结果与模型统计，不是投注指令；历史回测不代表未来表现。
        请通过合法渠道参与竞彩、北京单场与传统足彩，理性看待概率，量力而行。
      </p>
    </section>

    <p class="kq-footer">战神侃球大数据 · 移动版 v1.0</p>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { loadUnified, pct, fmtTime, MAIN_ORIGIN, MAIN_LOGIN } from '../data'

export default {
  name: 'Me',
  setup () {
    const uni = ref(null)
    const mainHome = MAIN_ORIGIN
    const mainLogin = MAIN_LOGIN
    const bt = computed(() => (uni.value && uni.value.backtest) || null)
    const split = computed(() => (uni.value && uni.value.split) || {})
    onMounted(async () => {
      try { uni.value = await loadUnified() } catch (e) { /* 我的页网络失败时保留静态说明 */ }
    })
    return { uni, bt, split, pct, fmtTime, mainHome, mainLogin }
  }
}
</script>
