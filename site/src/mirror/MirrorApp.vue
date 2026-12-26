<template>
  <div>
    <header class="tnav">
      <div class="tnav-inner">
        <router-link to="/prematchSheet" class="brand" title="战神米粒之家">
          <span class="brand-logo brand-logo-text">战</span>
          <span class="brand-text">
            <span class="brand-name">战神米粒</span>
            <span class="brand-sub">AI Football Lab · 公开数据</span>
          </span>
        </router-link>

        <nav class="tnav-links">
          <router-link
            v-for="item in navItems"
            :key="item.to"
            :to="item.to"
            class="tnav-link"
            :class="{ on: $route.path === item.to }"
          >{{ item.label }}</router-link>
          <a class="tnav-link tnav-link-ext" :href="KANQIU_URL" title="战神侃球大数据（移动版）">
            侃球数据<span class="ext">↗</span>
          </a>
        </nav>

        <div class="tnav-right">
          <a class="guest-login-btn" :href="MAIN_LOGIN" target="_blank" rel="noopener">
            <span class="lg">登录 / 开通会员</span><span class="sm">登录</span>
          </a>
        </div>
      </div>
    </header>
    <router-view></router-view>
  </div>
</template>

<script>
/** 主站（完整模型与会员模块在那边，需登录） */
const MAIN_SITE = 'https://zhansheng-mili.app.workbuddy.host/'
const SHARE_CODE = '3ZXBO65PES'
const MAIN_LOGIN = `${MAIN_SITE}?sharecode=${SHARE_CODE}#/login`

export default {
  name: 'MirrorApp',
  data () {
    return {
      MAIN_LOGIN,
      // 侃球 H5 独立入口：与镜像站同域部署在 <base>kanqiu/
      KANQIU_URL: new URL('kanqiu/', window.location.href).toString(),
      navItems: [
        { to: '/prematchSheet', label: '赛前对照单' },
        { to: '/blog', label: '博客' }
      ]
    }
  }
}
</script>
