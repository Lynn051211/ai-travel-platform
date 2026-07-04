<template>
  <div>
    <h3 style="margin-bottom:16px;">景点导览</h3>
    <div style="margin-bottom:8px;display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
      <span style="font-size:13px;color:#666;">地区：</span>
      <el-button :type="attrRegion === '' ? 'primary' : ''" size="small" @click="attrRegion=''">全部</el-button>
      <el-button :type="attrRegion === '亚洲' ? 'primary' : ''" size="small" @click="attrRegion='亚洲'; loadByRegion()">亚洲</el-button>
      <el-button :type="attrRegion === '欧洲' ? 'primary' : ''" size="small" @click="attrRegion='欧洲'; loadByRegion()">欧洲</el-button>
      <el-button :type="attrRegion === '美洲' ? 'primary' : ''" size="small" @click="attrRegion='美洲'; loadByRegion()">美洲</el-button>
      <el-button :type="attrRegion === '大洋洲' ? 'primary' : ''" size="small" @click="attrRegion='大洋洲'; loadByRegion()">大洋洲</el-button>
      <el-button :type="attrRegion === '非洲' ? 'primary' : ''" size="small" @click="attrRegion='非洲'; loadByRegion()">非洲</el-button>
    </div>
    <div style="margin-bottom:12px;display:flex;gap:10px;align-items:center;">
      <el-input v-model="cityName" placeholder="输入城市名称" style="width:220px;" @keyup.enter="search" />
      <el-button type="primary" @click="search">搜索</el-button>
    </div>
    <el-row :gutter="16">
      <el-col :span="6" v-for="a in attractions" :key="a.id">
        <el-card shadow="hover" :body-style="{ padding: '0' }" @click="$router.push(`/attraction/${a.id}`)" style="cursor:pointer;">
          <ImageGallery v-if="a.image_url" :images="a.image_url" :max-height="'160px'" />
          <div v-else style="height:140px;background:#e8ecf1;border-radius:8px 8px 0 0;display:flex;align-items:center;justify-content:center;font-size:36px;"></div>
          <div style="padding:12px;">
            <h4>{{ a.name }}</h4>
            <p style="font-size:12px;color:#999;margin:4px 0;">{{ a.rating }} · {{ a.price }} · {{ a.open_time }}</p>
            <p style="font-size:13px;color:#666;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">{{ a.description?.slice(0, 60) }}</p>
          </div>
        </el-card>
      </el-col>
    </el-row>
    <el-empty v-if="attractions.length === 0 && searched" description="该城市暂无景点" />
    <el-empty v-if="!searched" description="输入城市名称搜索景点" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from "vue";
import { cityApi, contentApi } from "../api";
import { ElMessage } from "element-plus";
import ImageGallery from "../components/ImageGallery.vue";

const cityName = ref("");
const attrRegion = ref("");
const attractions = ref<any[]>([]);
const searched = ref(false);

async function loadAll() {
  searched.value = true;
  try { attractions.value = (await contentApi.attractions()).data; } catch { attractions.value = []; }
}

watch(attrRegion, async (val) => {
  if (val === '') await loadAll();
  else await loadByRegion();
});

onMounted(loadAll);

async function loadByRegion() {
  searched.value = true;
  try {
    const cities = (await cityApi.list()).data;
    const ids = cities.filter((c: any) => c.region === attrRegion.value).map((c: any) => c.id);
    if (ids.length) {
      const all = (await contentApi.attractions()).data;
      attractions.value = all.filter((a: any) => ids.includes(a.city_id));
    } else { attractions.value = []; }
  } catch { attractions.value = []; }
}

async function search() {
  if (!cityName.value.trim()) { ElMessage.warning("请输入城市名称"); return; }
  searched.value = true;
  try {
    const cities = (await cityApi.list()).data;
    const found = cities.find((c: any) => c.name === cityName.value.trim() || c.name.includes(cityName.value.trim()));
    if (found) {
      attractions.value = (await contentApi.attractions(found.id)).data;
    } else {
      attractions.value = [];
      ElMessage.warning("未找到该城市");
    }
  } catch { attractions.value = []; }
}
</script>
