<template>
  <div>
    <h3 style="margin-bottom:16px;">🆘 紧急求助</h3>
    <el-card>
      <el-form :inline="true">
        <el-form-item label="目的地"><el-input v-model="city" placeholder="如：泰国" style="width:180px;" /></el-form-item>
        <el-form-item><el-button type="danger" @click="query" :loading="l">查询紧急信息</el-button></el-form-item>
      </el-form>
      <div v-if="r" class="result-wrapper"><span class="result-clear" @click="r=''">✕</span><div v-html="marked.parse(r)" class="ai-result"></div></div>
      <el-empty v-if="!r && !l" description="输入目的地，获取紧急电话、大使馆、医院等安全信息" />
    </el-card>
  </div>
</template>
<script setup lang="ts">
import { ref } from "vue"; import { aiApi } from "../api"; import { marked } from "marked"; import { ElMessage } from "element-plus";
const city = ref(""), l = ref(false), r = ref("");
async function query() {
  if (!city.value.trim()) { ElMessage.warning("请输入目的地"); return; }
  l.value = true;
  try { r.value = (await aiApi.emergency(city.value)).data.answer; }
  catch { r.value = "查询失败"; } finally { l.value = false; }
}
</script>
<style scoped>.ai-result { margin-top:16px;padding:20px;background:#fafbfc;border-radius:8px;line-height:1.8; }
.ai-result :deep(table) { width:100%;border-collapse:collapse;margin:12px 0; }
.ai-result :deep(th) { background:#e74c3c;color:#fff;padding:10px 14px;text-align:left; }
.ai-result :deep(td) { padding:10px 14px;border-bottom:1px solid #ebeef5; }
.ai-result :deep(tr:nth-child(even) td) { background:#fef5f5; }</style>
