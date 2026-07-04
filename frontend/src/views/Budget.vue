<template>
  <div>
    <h3 style="margin-bottom:16px;">💰 预算规划</h3>
    <el-card>
      <el-form :inline="true">
        <el-form-item label="城市"><el-input v-model="city" placeholder="如：三亚" /></el-form-item>
        <el-form-item label="天数"><el-input-number v-model="days" :min="1" :max="30" /></el-form-item>
        <el-form-item label="人数"><el-input-number v-model="people" :min="1" :max="20" /></el-form-item>
        <el-form-item label="总预算(元)"><el-input-number v-model="budget" :min="500" :max="500000" :step="500" style="width:160px" /></el-form-item>
        <el-form-item><el-button type="primary" @click="query" :loading="l">规划行程</el-button></el-form-item>
      </el-form>
      <div v-if="r" class="result-wrapper"><span class="result-clear" @click="r=''">✕</span><div v-html="marked.parse(r)" class="ai-result"></div></div>
      <el-empty v-if="!r && !l" description="输入目的地、天数和预算，AI 为你规划最佳方案" />
    </el-card>
  </div>
</template>
<script setup lang="ts">
import { ref } from "vue"; import { aiApi } from "../api"; import { marked } from "marked"; import { ElMessage } from "element-plus";
const city = ref("三亚"), days = ref(3), people = ref(1), budget = ref(3000), l = ref(false), r = ref("");
async function query() {
  if (!city.value.trim()) { ElMessage.warning("请输入城市名称"); return; }
  l.value = true;
  try { r.value = (await aiApi.budget(city.value, days.value, people.value, budget.value)).data.answer; }
  catch { r.value = "规划失败"; } finally { l.value = false; }
}
</script>
<style scoped>
.ai-result { margin-top:16px;padding:20px;background:#fafbfc;border-radius:8px;line-height:1.8; }
.ai-result :deep(table) { width:100%;border-collapse:collapse;margin:12px 0; }
.ai-result :deep(th) { background:#667eea;color:#fff;padding:10px 14px;text-align:left; }
.ai-result :deep(td) { padding:10px 14px;border-bottom:1px solid #ebeef5; }
.ai-result :deep(tr:nth-child(even) td) { background:#f5f7fa; }
</style>
