<template>
  <div class="skeleton-wrap">
    <div class="skeleton-card" v-for="i in count" :key="i">
      <div class="sk-line sk-img"></div>
      <div class="sk-line sk-title"></div>
      <div class="sk-line sk-text short"></div>
    </div>
  </div>
</template>
<script setup lang="ts">defineProps<{ count?: number }>();</script>
<style scoped>
.skeleton-wrap { display:flex;flex-wrap:wrap;gap:16px; }
.skeleton-card { width:calc(25% - 12px);background:#fff;border-radius:14px;padding:0;overflow:hidden;border:1px solid #eef0f5; }
.sk-line { background:linear-gradient(90deg,#f0f0f0 25%,#e0e0e0 50%,#f0f0f0 75%);background-size:200% 100%;animation:shimmer 1.5s infinite;border-radius:6px; }
.sk-img { height:140px;border-radius:0;margin-bottom:12px; }
.sk-title { height:16px;width:70%;margin:0 12px 8px; }
.sk-text { height:12px;width:90%;margin:0 12px 12px; }
.sk-text.short { width:50%; }
@keyframes shimmer { 0% { background-position:-200% 0; } 100% { background-position:200% 0; } }
@media (max-width:768px){.skeleton-card{width:calc(50% - 8px)}}
@media (max-width:480px){.skeleton-card{width:100%}}
</style>
