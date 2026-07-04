<template>
  <div class="gallery-wrapper" v-if="urls.length" @mouseenter="pauseAuto" @mouseleave="resumeAuto">
    <div class="gallery-main" @click="openLightbox(activeIdx)" :class="{ 'has-auto': autoplay }">
      <img :src="urls[activeIdx]" class="gallery-img" :style="imgStyle" />
      <div v-if="urls.length > 1" class="gallery-nav">
        <span class="nav-arrow left" @click.stop="prev">&lt;</span>
        <span class="nav-counter">{{ activeIdx + 1 }} / {{ urls.length }}</span>
        <span class="nav-arrow right" @click.stop="next">&gt;</span>
      </div>
      <div v-if="urls.length > 1" class="gallery-dots">
        <span v-for="(_, i) in urls" :key="i" :class="['dot', { active: i === activeIdx }]" @click.stop="activeIdx = i" />
      </div>
    </div>

    <Teleport to="body">
      <div v-if="lightbox" class="lightbox-overlay" @click="lightbox = false">
        <span class="lb-close" @click="lightbox = false">✕</span>
        <span v-if="urls.length > 1" class="lb-arrow lb-left" @click.stop="lbPrev">&lt;</span>
        <img :src="urls[lbIdx]" class="lb-img" @click.stop />
        <span v-if="urls.length > 1" class="lb-arrow lb-right" @click.stop="lbNext">&gt;</span>
        <span v-if="urls.length > 1" class="lb-counter">{{ lbIdx + 1 }} / {{ urls.length }}</span>
        <div v-if="urls.length > 1" class="lb-dots">
          <span v-for="(_, i) in urls" :key="i" :class="['dot', { active: i === lbIdx }]" @click.stop="lbIdx = i" />
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, onUnmounted } from "vue";

const props = defineProps<{
  images: string;
  autoplay?: boolean;
  interval?: number;
  maxHeight?: string;
}>();

const urls = ref<string[]>([]);
const activeIdx = ref(0);
const lightbox = ref(false);
const lbIdx = ref(0);
let timer: ReturnType<typeof setInterval> | null = null;

function parse() {
  try { urls.value = JSON.parse(props.images || "[]"); }
  catch {
    // single URL fallback
    if (props.images && props.images.startsWith("/")) urls.value = [props.images];
    else urls.value = [];
  }
}

watch(() => props.images, parse);
onMounted(parse);

const imgStyle = props.maxHeight ? { maxHeight: props.maxHeight } : {};

function prev() { activeIdx.value = activeIdx.value > 0 ? activeIdx.value - 1 : urls.value.length - 1; }
function next() { activeIdx.value = activeIdx.value < urls.value.length - 1 ? activeIdx.value + 1 : 0; }
function openLightbox(i: number) { lbIdx.value = i; lightbox.value = true; }
function lbPrev() { lbIdx.value = lbIdx.value > 0 ? lbIdx.value - 1 : urls.value.length - 1; }
function lbNext() { lbIdx.value = lbIdx.value < urls.value.length - 1 ? lbIdx.value + 1 : 0; }

function startAuto() {
  if (!props.autoplay || urls.value.length <= 1) return;
  timer = setInterval(() => { activeIdx.value = (activeIdx.value + 1) % urls.value.length; }, props.interval || 3000);
}
function pauseAuto() { if (timer) clearInterval(timer); }
function resumeAuto() { if (props.autoplay && urls.value.length > 1) startAuto(); }

onMounted(startAuto);
onUnmounted(() => { if (timer) clearInterval(timer); });
</script>

<style scoped>
.gallery-wrapper { margin:8px 0; }
.gallery-main { position:relative;cursor:pointer;border-radius:10px;overflow:hidden;background:#f0f0f0; }
.gallery-img { width:100%;max-height:360px;object-fit:contain;display:block; }
.gallery-nav { position:absolute;top:50%;left:0;right:0;transform:translateY(-50%);display:flex;justify-content:space-between;padding:0 4px;pointer-events:none; }
.nav-arrow { pointer-events:auto;cursor:pointer;font-size:22px;line-height:1;padding:6px 10px;border-radius:50%;background:rgba(0,0,0,.35);color:#fff;transition:background .15s;user-select:none; }
.nav-arrow:hover { background:rgba(0,0,0,.55); }
.nav-counter { position:absolute;bottom:8px;right:12px;font-size:11px;color:#fff;background:rgba(0,0,0,.4);padding:2px 8px;border-radius:10px; }
.gallery-dots { position:absolute;bottom:8px;left:50%;transform:translateX(-50%);display:flex;gap:6px; }
.dot { width:8px;height:8px;border-radius:50%;background:rgba(255,255,255,.5);cursor:pointer; }
.dot.active { background:#fff; }

.lightbox-overlay { position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.92);display:flex;align-items:center;justify-content:center; }
.lb-close { position:absolute;top:20px;right:24px;color:#fff;font-size:28px;cursor:pointer;z-index:1; }
.lb-img { max-width:92vw;max-height:88vh;object-fit:contain; }
.lb-arrow { position:absolute;top:50%;transform:translateY(-50%);color:#fff;font-size:42px;cursor:pointer;padding:14px;user-select:none;opacity:.6;transition:opacity .15s; }
.lb-arrow:hover { opacity:1; }
.lb-left { left:16px; }
.lb-right { right:16px; }
.lb-counter { position:absolute;bottom:24px;left:50%;transform:translateX(-50%);color:#fff;font-size:13px;opacity:.6; }
.lb-dots { position:absolute;bottom:48px;left:50%;transform:translateX(-50%);display:flex;gap:8px; }
</style>
