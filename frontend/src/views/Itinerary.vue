<template>
  <div>
    <h3 style="margin-bottom:16px;">🗺️ 行程助手</h3>
    <el-card>
      <el-form :inline="true">
        <el-form-item label="城市"><el-input v-model="city" placeholder="如：成都" /></el-form-item>
        <el-form-item label="天数"><el-input-number v-model="days" :min="1" :max="14" /></el-form-item>
        <el-form-item label="偏好"><el-input v-model="interests" placeholder="如：美食、历史" /></el-form-item>
        <el-form-item><el-button type="primary" @click="query" :loading="l" size="large">✨ AI 生成行程</el-button></el-form-item>
      </el-form>
      <div v-if="r" class="result-wrapper"><span class="result-clear" @click="r=''">✕</span><div v-html="marked.parse(r)" class="ai-result"></div></div>
      <el-empty v-if="!r && !l" description="告诉 AI 你的目的地，一键生成每日游玩路线" />
    </el-card>
  </div>
</template>
<script setup lang="ts">
import { ref } from "vue"; import { aiApi } from "../api"; import { marked } from "marked";
const city = ref("成都"), days = ref(3), interests = ref("美食"), l = ref(false), r = ref("");
import { ElMessage } from "element-plus";
async function query() { if (!city.value.trim()) { ElMessage.warning("请输入城市名称"); return; } l.value = true; try { r.value = (await aiApi.itinerary(city.value, days.value, interests.value)).data.answer; } catch { r.value = "生成失败"; } finally { l.value = false; } }
</script>
<style scoped>.ai-result { margin-top:16px;padding:16px;background:#fafbfc;border-radius:8px;line-height:1.8;white-space:pre-wrap; }</style>
