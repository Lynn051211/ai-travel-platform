<template>
  <div>
    <h3 style="margin-bottom:16px;">🌐 实时翻译</h3>
    <el-card>
      <el-form :inline="true">
        <el-form-item label="目标语言">
          <el-select v-model="target" teleported style="width:140px">
            <el-option v-for="l in langs" :key="l" :label="l" :value="l" />
          </el-select>
        </el-form-item>
        <el-form-item><el-button type="primary" @click="translate" :loading="l">翻译</el-button></el-form-item>
      </el-form>
      <el-input v-model="text" type="textarea" :rows="5" placeholder="输入要翻译的文本…" style="margin-bottom:12px;" />
      <div v-if="result" v-html="marked.parse(result)" class="ai-result" />
      <el-empty v-if="!result && !l" description="输入文本，选择目标语言开始翻译" />
    </el-card>
  </div>
</template>
<script setup lang="ts">
import { ref } from "vue"; import { aiApi } from "../api"; import { marked } from "marked"; import { ElMessage } from "element-plus";
const text = ref(""), target = ref("中文"), l = ref(false), result = ref("");
const langs = ["中文", "English", "日本語", "한국어", "Français", "Deutsch", "Español", "Italiano", "ไทย", "Tiếng Việt", "Русский", "العربية"];
async function translate() {
  if (!text.value.trim()) { ElMessage.warning("请输入要翻译的文本"); return; }
  l.value = true;
  try { const { data } = await aiApi.translate(text.value, target.value); result.value = data.answer; } catch { result.value = "翻译失败"; } finally { l.value = false; }
}
</script>
<style scoped>.ai-result { margin-top:16px;padding:16px;background:#fafbfc;border-radius:8px;line-height:1.8;white-space:pre-wrap; }</style>
