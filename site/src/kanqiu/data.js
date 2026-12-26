/**
 * 侃球 H5 数据加载与公共工具
 *
 * 数据文件由主站脚本生成在 site/public/data/，部署后位于同域 /data/。
 * 侃球入口在 /kanqiu/ 下，所以用 ../data/ 相对当前页面解析到根 /data/。
 */
const cache = {}

export function dataUrl (name) {
  const base = new URL('../data/', window.location.href)
  return new URL(name, base).toString()
}

export function fetchJson (name) {
  if (!cache[name]) {
    cache[name] = fetch(dataUrl(name), { cache: 'no-cache' }).then(res => {
      if (!res.ok) throw new Error('HTTP ' + res.status)
      return res.json()
    }).catch(err => {
      delete cache[name]
      throw err
    })
  }
  return cache[name]
}

export const loadUnified = () => fetchJson('unifiedProbs.json')
export const loadRules = () => fetchJson('oddsRules.json')
export const loadGuoguo = () => fetchJson('guoguoProbs.json')

/** 分享码（主站登录链接用，与镜像站一致） */
export const SHARE_CODE = '3ZXBO65PES'

/**
 * 主站根地址。
 * 主站部署下，侃球在 /kanqiu/，上一级就是主站根；
 * 镜像站部署（Pages 子路径）下，上一级是镜像根而非主站，构建时由 define 注入真实主站地址。
 */
export const MAIN_ORIGIN = (typeof __KQ_MAIN_ORIGIN__ !== 'undefined' && __KQ_MAIN_ORIGIN__) ||
  new URL('../', window.location.href).toString()

/** 主站登录入口（带分享码） */
export const MAIN_LOGIN = MAIN_ORIGIN.replace(/\/?$/, '/') + '?sharecode=' + SHARE_CODE + '#/login'

/** 把 ISO 时间格式化成北京时间 YYYY-MM-DD HH:mm */
export function fmtTime (s) {
  if (!s) return ''
  const d = new Date(s)
  if (Number.isNaN(d.getTime())) return String(s)
  const pad = n => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

export function pct (v) {
  if (v == null || Number.isNaN(Number(v))) return '—'
  return (Number(v) * 100).toFixed(1) + '%'
}

export function shortNum (n) {
  return String(n == null ? '' : n).replace(/^周[一二三四五六日天]\s*/, '')
}

export const FT_LAB = ['主胜', '平局', '客胜']
export const HH_LAB = ['让胜', '让平', '让负']

/** 按联赛名稳定映射 0~4 的卡片配色，保证同一联赛每天颜色一致 */
export function colorIdx (league) {
  const s = String(league || '')
  let h = 0
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0
  return h % 5
}

export function srcLabel (src) {
  if (src === 'crs_implied') return 'crs 比分反推'
  if (src === 'gateway_first') return '初盘赔率'
  return '收盘赔率'
}

/** 北京时间的今天 YYYY-MM-DD */
export function todayBJ () {
  const now = new Date()
  const bj = new Date(now.getTime() + (now.getTimezoneOffset() + 480) * 60000)
  const pad = n => String(n).padStart(2, '0')
  return `${bj.getFullYear()}-${pad(bj.getMonth() + 1)}-${pad(bj.getDate())}`
}

/** 默认日期：优先今天；没有今天的场次取最近的下一个比赛日；再没有取最新一天 */
export function defaultDay (days) {
  const arr = (days || []).map(String)
  if (!arr.length) return ''
  const today = todayBJ()
  if (arr.indexOf(today) >= 0) return today
  const up = arr.filter(d => d >= today).sort()
  if (up.length) return up[0]
  return arr.slice().sort().reverse()[0]
}

/** 在全部日期里按 mid 找一场比赛 */
export function findMatch (uniData, mid) {
  const days = (uniData && uniData.days) || {}
  for (const day of Object.keys(days)) {
    for (const m of days[day] || []) {
      if (String(m.mid) === String(mid)) return { match: m, day }
    }
  }
  return null
}
