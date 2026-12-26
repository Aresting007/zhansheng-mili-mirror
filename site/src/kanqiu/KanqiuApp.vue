<template>
  <div class="kq-app">
    <router-view />
    <nav class="kq-tabbar">
      <router-link to="/" class="kq-tab" :class="{ on: tab === 'matches' }">
        <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 7.2l3.6 2.6-1.4 4.2h-4.4L8.4 9.8 12 7.2z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M12 3.2v4M19.8 9.4l-4.2 2.3M16.6 19.2l-2.4-4.2M7.4 19.2l2.4-4.2M4.2 9.4l4.2 2.3" stroke="currentColor" stroke-width="1.5"/></svg>
        <span>今日比赛</span>
      </router-link>
      <router-link to="/leagues" class="kq-tab" :class="{ on: tab === 'leagues' }">
        <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="12.5" width="4" height="7.5" rx="1.2" fill="currentColor"/><rect x="10" y="8" width="4" height="12" rx="1.2" fill="currentColor"/><rect x="16" y="4.5" width="4" height="15.5" rx="1.2" fill="currentColor"/></svg>
        <span>联赛画像</span>
      </router-link>
      <router-link to="/me" class="kq-tab" :class="{ on: tab === 'me' }">
        <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8.2" r="4" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M4.5 20c.8-3.8 3.8-5.8 7.5-5.8s6.7 2 7.5 5.8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
        <span>我的</span>
      </router-link>
    </nav>
  </div>
</template>

<script>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

export default {
  name: 'KanqiuApp',
  setup () {
    const route = useRoute()
    const tab = computed(() => {
      if (route.path.startsWith('/leagues')) return 'leagues'
      if (route.path.startsWith('/me')) return 'me'
      return 'matches'
    })
    return { tab }
  }
}
</script>
