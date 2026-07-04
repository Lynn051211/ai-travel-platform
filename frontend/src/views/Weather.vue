<template>
  <div>
    <h3 style="margin-bottom:16px;">🌤️ 天气查询</h3>
    <el-card>
      <el-form :inline="true">
        <el-form-item label="城市"><el-input v-model="city" placeholder="如：北京" /></el-form-item>
        <el-form-item label="天数"><el-input-number v-model="days" :min="1" :max="14" /></el-form-item>
        <el-form-item><el-button type="primary" @click="query" :loading="loading">查询天气</el-button></el-form-item>
      </el-form>
      <div v-if="result" v-html="rendered" class="ai-result"></div>
      <el-empty v-if="!result && !loading" description="输入城市名查询天气预报" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { aiApi } from "../api";
import { marked } from "marked";
import { ElMessage } from "element-plus";

const city = ref("北京");
const days = ref(7);
const loading = ref(false);
const result = ref("");
const rendered = ref("");

async function query() {
  if (!city.value.trim()) { ElMessage.warning("请输入城市名称"); return; }
  loading.value = true;
  try {
    const { data } = await aiApi.weather(city.value, days.value);
    result.value = data.answer;
    rendered.value = marked.parse(data.answer) as string;
  } catch { result.value = "查询失败"; }
  finally { loading.value = false; }
}
</script>

<style scoped>
.ai-result { margin-top: 16px; padding: 16px; background: #fafbfc; border-radius: 8px; line-height: 1.8; white-space: pre-wrap; }
</style>
