<template>
  <div>
    <h3 style="margin-bottom:16px;">🍜 美食雷达</h3>
    <el-card>
      <el-form :inline="true">
        <el-form-item label="城市"><el-input v-model="city" placeholder="如：成都" /></el-form-item>
        <el-form-item label="菜系偏好"><el-input v-model="cuisine" placeholder="如：火锅、川菜" /></el-form-item>
        <el-form-item><el-button type="primary" @click="query" :loading="l">搜索美食</el-button></el-form-item>
      </el-form>
      <div v-if="r" class="result-wrapper"><span class="result-clear" @click="r=''">✕</span><div v-html="marked.parse(r)" class="ai-result"></div></div>
      <el-empty v-if="!r && !l" description="输入城市名，发现当地必吃美食" />
    </el-card>
  </div>
</template>
<script setup lang="ts">
import { ref } from "vue"; import { aiApi } from "../api"; import { marked } from "marked";
const city = ref("成都"), cuisine = ref("火锅"), l = ref(false), r = ref("");
import { ElMessage } from "element-plus";
async function query() { if (!city.value.trim()) { ElMessage.warning("请输入城市名称"); return; } l.value = true; try { r.value = (await aiApi.food(city.value, cuisine.value)).data.answer; } catch { r.value = "查询失败"; } finally { l.value = false; } }
</script>
<style scoped>.ai-result { margin-top:16px;padding:16px;background:#fafbfc;border-radius:8px;line-height:1.8;white-space:pre-wrap; }</style>
