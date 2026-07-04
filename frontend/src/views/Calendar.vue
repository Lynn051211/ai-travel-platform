<template>
  <div>
    <h3 style="margin-bottom:16px;">旅行日历</h3>
    <el-card>
      <el-form :inline="true">
        <el-form-item label="目的地"><el-input v-model="city" placeholder="如：东京" style="width:180px;" /></el-form-item>
        <el-form-item label="偏好"><el-select v-model="pref" teleported style="width:140px;"><el-option v-for="p in ['综合','赏樱','滑雪','海滩','购物','美食','文化']" :key="p" :label="p" :value="p" /></el-select></el-form-item>
        <el-form-item><el-button type="primary" @click="query" :loading="l">查询最佳时间</el-button></el-form-item>
      </el-form>
      <div v-if="r" class="result-wrapper"><span class="result-clear" @click="r=''">✕</span><div v-html="marked.parse(r)" class="ai-result"></div></div>
      <el-empty v-if="!r && !l" description="输入目的地，了解最佳旅行时间和当地节日" />
    </el-card>
  </div>
</template>
<script setup lang="ts">
import { ref } from "vue"; import { aiApi } from "../api"; import { marked } from "marked"; import { ElMessage } from "element-plus";
const city = ref("东京"), pref = ref("综合"), l = ref(false), r = ref("");
async function query() {
  if (!city.value.trim()) { ElMessage.warning("请输入城市名称"); return; }
  l.value = true;
  try { r.value = (await aiApi.calendar(city.value, pref.value)).data.answer; }
  catch { r.value = "查询失败"; } finally { l.value = false; }
}
</script>
<style scoped>.ai-result { margin-top:16px;padding:20px;background:#fafbfc;border-radius:8px;line-height:1.8; }
.ai-result :deep(table) { width:100%;border-collapse:collapse;margin:12px 0; }
.ai-result :deep(th) { background:#667eea;color:#fff;padding:10px 14px;text-align:left; }
.ai-result :deep(td) { padding:10px 14px;border-bottom:1px solid #ebeef5; }
.ai-result :deep(tr:nth-child(even) td) { background:#f5f7fa; }</style>
