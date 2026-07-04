<template>
  <div>
    <h3 style="margin-bottom:16px;">🛂 签证查询</h3>
    <el-card>
      <el-form :inline="true" style="margin-bottom:16px;">
        <el-form-item label="国籍"><el-input v-model="nationality" placeholder="如：中国" style="width:140px" /></el-form-item>
        <el-form-item label="目的地"><el-input v-model="destination" placeholder="如：日本" style="width:140px" /></el-form-item>
        <el-form-item><el-button type="primary" @click="query" :loading="l">查询签证</el-button></el-form-item>
      </el-form>
      <div v-if="result" v-html="marked.parse(result)" class="ai-result" />
      <el-empty v-if="!result && !l" description="输入国籍和目的地，查询签证要求" />
    </el-card>
  </div>
</template>
<script setup lang="ts">
import { ref } from "vue"; import { aiApi } from "../api"; import { marked } from "marked";
const nationality = ref("中国"), destination = ref("日本"), l = ref(false), result = ref("");
async function query() {
  if (!nationality.value.trim()) { ElMessage.warning("请输入国籍"); return; }
  if (!destination.value.trim()) { ElMessage.warning("请输入目的地"); return; }
  l.value = true;
  try { const { data } = await aiApi.visa(nationality.value, destination.value); result.value = data.answer; } catch { result.value = "查询失败"; } finally { l.value = false; }
}
</script>
<style scoped>
.ai-result { margin-top:16px;padding:20px;background:#fafbfc;border-radius:8px;line-height:1.8; }
.ai-result :deep(table) { width:100%;border-collapse:collapse;margin:12px 0; }
.ai-result :deep(th) { background:#667eea;color:#fff;padding:10px 14px;text-align:left;font-weight:600; }
.ai-result :deep(td) { padding:10px 14px;border-bottom:1px solid #ebeef5; }
.ai-result :deep(tr:nth-child(even) td) { background:#f5f7fa; }
.ai-result :deep(h2), .ai-result :deep(h3) { margin:12px 0 8px;color:#333; }
.ai-result :deep(ul), .ai-result :deep(ol) { padding-left:20px;margin:8px 0; }
.ai-result :deep(li) { margin:4px 0; }
</style>
