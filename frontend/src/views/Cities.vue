<template>
  <div>
    <h3 style="margin-bottom:16px;">城市导览</h3>
    <div style="margin-bottom:12px;display:flex;gap:6px;flex-wrap:wrap;">
      <el-button :type="region === '' ? 'primary' : ''" size="small" @click="region=''">全部</el-button>
      <el-button :type="region === '亚洲' ? 'primary' : ''" size="small" @click="region='亚洲'">🌏 亚洲</el-button>
      <el-button :type="region === '欧洲' ? 'primary' : ''" size="small" @click="region='欧洲'">🌍 欧洲</el-button>
      <el-button :type="region === '美洲' ? 'primary' : ''" size="small" @click="region='美洲'">🌎 美洲</el-button>
      <el-button :type="region === '大洋洲' ? 'primary' : ''" size="small" @click="region='大洋洲'">🏝️ 大洋洲</el-button>
      <el-button :type="region === '非洲' ? 'primary' : ''" size="small" @click="region='非洲'">🌍 非洲</el-button>
    </div>
    <div v-if="region" style="margin-bottom:8px;display:flex;gap:6px;flex-wrap:wrap;">
      <el-button :type="sub === '' ? 'success' : ''" size="small" @click="sub=''">全部</el-button>
      <el-button v-for="s in subs" :key="s" :type="sub === s ? 'success' : ''" size="small" @click="sub=s">{{ s }}</el-button>
    </div>
    <el-row :gutter="16">
      <el-col :span="6" v-for="c in filteredCities" :key="c.id">
        <el-card shadow="hover" :body-style="{ padding: '0' }" @click="$router.push(`/city/${c.id}`)" style="cursor:pointer;">
          <ImageGallery v-if="c.image_url" :images="c.image_url" :max-height="'160px'" />
          <div v-else style="height:140px;background:linear-gradient(135deg,#667eea,#764ba2);display:flex;align-items:center;justify-content:center;color:#fff;font-size:28px;font-weight:700;">{{ c.name }}</div>
          <div style="padding:12px;">
            <h4>{{ c.name }} <el-tag size="small">{{ c.province }}/{{ c.country }}</el-tag></h4>
            <p style="font-size:13px;color:#999;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">{{ c.description }}</p>
          </div>
        </el-card>
      </el-col>
    </el-row>
    <el-empty v-if="filteredCities.length === 0" description="该地区暂无城市" />
  </div>
</template>
<script setup lang="ts">
import { ref, computed, onMounted, watch } from "vue"; import { cityApi } from "../api";
import ImageGallery from "../components/ImageGallery.vue";
const cities = ref<any[]>([]);
const region = ref("");
const sub = ref("");
watch(region, () => { sub.value = ""; });

const regionSubs: Record<string, string[]> = {
  "亚洲": ["东亚","东南亚","南亚","西亚","中亚","北亚"],
  "欧洲": ["西欧","东欧","南欧","北欧","中欧"],
  "非洲": ["北非","西非","中非","东非","南非"],
  "大洋洲": ["澳新区域","太平洋群岛"],
  "美洲": ["北美洲","中美洲","加勒比群岛","南美洲"],
};
const subs = computed(() => regionSubs[region.value] || []);
const filteredCities = computed(() => {
  let list = cities.value;
  if (region.value) { list = list.filter(c => c.region === region.value); }
  if (sub.value) { list = list.filter(c => c.subregion === sub.value); }
  return list;
});

onMounted(async () => {
  try { cities.value = (await cityApi.list()).data; } catch {}
  // reset sub when region changes
  const _orig = region;
  // actually let's watch with a simple trigger
});
</script>
