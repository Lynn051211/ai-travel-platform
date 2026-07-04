<template>
  <div>
    <h3 style="margin-bottom:16px;">⭐ 我的收藏</h3>
    <el-table :data="favorites" style="width:100%;" v-if="favorites.length > 0">
      <el-table-column prop="item_type" label="类型" width="100">
        <template #default="{ row }">
          <el-tag :type="row.item_type === 'note' ? 'success' : row.item_type === 'attraction' ? 'primary' : 'warning'" size="small">{{ typeLabel(row.item_type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="item_id" label="ID" width="80" />
      <el-table-column prop="created_at" label="收藏时间">
        <template #default="{ row }">{{ row.created_at?.slice(0, 10) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button size="small" type="danger" @click="removeFav(row)">取消收藏</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-empty v-if="favorites.length === 0" description="还没有收藏哦，去探索一下吧" />
  </div>
</template>
<script setup lang="ts">
import { ref, onMounted } from "vue"; import { contentApi } from "../api"; import { ElMessage } from "element-plus";
const favorites = ref<any[]>([]);
function typeLabel(t: string) { return { attraction: "景点", restaurant: "餐厅", note: "游记", hotel: "酒店" }[t] || t; }
async function load() { try { favorites.value = (await contentApi.favorites()).data; } catch {} }
async function removeFav(row: any) { try { await contentApi.toggleFavorite(row.item_type, row.item_id); ElMessage.success("已取消"); load(); } catch {} }
onMounted(load);
</script>
