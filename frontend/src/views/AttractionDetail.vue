<template>
  <div>
    <el-button text @click="$router.back()">← 返回</el-button>
    <h2 style="margin:12px 0;">{{ attr?.name }}</h2>
    <ImageGallery v-if="attr?.image_url" :images="attr.image_url" :autoplay="true" :interval="3500" :max-height="'400px'" />
    <div v-else style="height:200px;background:#e8ecf1;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:48px;margin:12px 0;"></div>

    <el-descriptions :column="2" border style="margin-top:16px;">
      <el-descriptions-item label="评分">{{ attr?.rating }}</el-descriptions-item>
      <el-descriptions-item label="票价">{{ attr?.price }}</el-descriptions-item>
      <el-descriptions-item label="开放时间">{{ attr?.open_time }}</el-descriptions-item>
      <el-descriptions-item label="地址">{{ attr?.address }}</el-descriptions-item>
      <el-descriptions-item label="描述" :span="2">{{ attr?.description }}</el-descriptions-item>
    </el-descriptions>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from "vue";
import { useRoute } from "vue-router";
import { contentApi } from "../api";
import ImageGallery from "../components/ImageGallery.vue";

const route = useRoute();
const attr = ref<any>(null);

async function loadAttr() {
  const id = Number(route.params.id);
  try {
    const res = await fetch(`/api/attractions/${id}`, { headers: { Authorization: `Bearer ${localStorage.getItem('token')||''}` } });
    attr.value = await res.json();
  } catch {}
}

onMounted(loadAttr);
watch(() => route.params.id, loadAttr);
</script>
