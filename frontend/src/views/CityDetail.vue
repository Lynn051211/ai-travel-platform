<template>
  <div>
    <el-button text @click="$router.back()">← 返回</el-button>
    <h2 style="margin:12px 0;">{{ city?.name }} <el-tag>{{ city?.province }}/{{ city?.country }}</el-tag></h2>
    <p style="color:#666;">{{ city?.description }}</p>
    <ImageGallery v-if="city?.image_url" :images="city.image_url" :autoplay="true" :interval="3500" :max-height="'400px'" />

    <el-divider>景点推荐</el-divider>
    <el-row :gutter="16">
      <el-col :span="8" v-for="a in attractions" :key="a.id">
        <el-card shadow="hover" @click="$router.push(`/attraction/${a.id}`)" style="cursor:pointer;">
          <ImageGallery v-if="a.image_url" :images="a.image_url" :max-height="'180px'" />
          <div v-else style="height:120px;background:#e8ecf1;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:36px;"></div>
          <h4 style="margin:8px 0 4px;">{{ a.name }}</h4>
          <p style="font-size:12px;color:#999;">{{ a.rating }} · {{ a.price }} · {{ a.open_time }}</p>
          <p style="font-size:13px;color:#666;">{{ a.description?.slice(0, 80) }}...</p>
          <el-button size="small" :type="favButtons[a.id] ? 'warning' : 'default'" @click="toggleFav('attraction', a.id)" style="margin-top:4px;">
            {{ favButtons[a.id] ? '★ 已收藏' : '☆ 收藏' }}
          </el-button>
        </el-card>
      </el-col>
    </el-row>
    <el-empty v-if="attractions.length === 0" description="暂无景点推荐" />

    <el-divider>美食推荐</el-divider>
    <el-row :gutter="16">
      <el-col :span="8" v-for="r in restaurants" :key="r.id">
        <el-card shadow="hover">
          <h4>{{ r.name }} <el-tag size="small">{{ r.cuisine }}</el-tag></h4>
          <p style="font-size:12px;color:#999;">{{ r.rating }} · {{ r.avg_price }}</p>
          <p style="font-size:13px;color:#666;">{{ r.address }}</p>
          <el-button size="small" :type="favR[r.id] ? 'warning' : 'default'" @click="toggleFav('restaurant', r.id)">
            {{ favR[r.id] ? '★ 已收藏' : '☆ 收藏' }}
          </el-button>
        </el-card>
      </el-col>
    </el-row>
    <el-empty v-if="restaurants.length === 0" description="暂无美食推荐" />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, watch } from "vue";
import { useRoute } from "vue-router";
import { cityApi, contentApi } from "../api";
import { ElMessage } from "element-plus";
import ImageGallery from "../components/ImageGallery.vue";

const route = useRoute();
const city = ref<any>(null);
const attractions = ref<any[]>([]);
const restaurants = ref<any[]>([]);
const favButtons = reactive<Record<number, boolean>>({});
const favR = reactive<Record<number, boolean>>({});

async function loadCity() {
  const id = Number(route.params.id);
  try {
    const [cRes, aRes, rRes] = await Promise.all([
      cityApi.list(),
      contentApi.attractions(id),
      contentApi.restaurants(id),
    ]);
    city.value = cRes.data.find((c: any) => c.id === id);
    attractions.value = aRes.data;
    restaurants.value = rRes.data;
  } catch {}
}

onMounted(loadCity);
watch(() => route.params.id, loadCity);

async function toggleFav(type: string, id: number) {
  try {
    const { data } = await contentApi.toggleFavorite(type, id);
    if (type === "attraction") favButtons[id] = data.favorited;
    else favR[id] = data.favorited;
    ElMessage.success(data.favorited ? "已收藏" : "已取消收藏");
  } catch { ElMessage.error("操作失败"); }
}
</script>
