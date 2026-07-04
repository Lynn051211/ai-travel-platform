<template>
  <div>
    <h3 style="margin-bottom:16px;">🧳 打包清单</h3>
    <el-card>
      <el-form :inline="true">
        <el-form-item label="城市"><el-input v-model="city" placeholder="如：哈尔滨" /></el-form-item>
        <el-form-item label="天数"><el-input-number v-model="days" :min="1" :max="30" /></el-form-item>
        <el-form-item label="季节"><el-radio-group v-model="season"><el-radio-button v-for="s in ['春季','夏季','秋季','冬季']" :key="s" :value="s">{{ s }}</el-radio-button></el-radio-group></el-form-item>
        <el-form-item><el-button type="primary" @click="query" :loading="l">生成清单</el-button></el-form-item>
      </el-form>
      <div v-if="r" class="result-wrapper"><span class="result-clear" @click="r=''">✕</span><div v-html="marked.parse(r)" class="ai-result"></div></div>
      <el-empty v-if="!r && !l" description="输入目的地和季节生成打包清单" />
    </el-card>
  </div>
</template>
<script setup lang="ts">
import { ref } from "vue"; import { aiApi } from "../api"; import { marked } from "marked"; import { ElMessage } from "element-plus";
const city = ref("哈尔滨"), days = ref(3), season = ref("冬季"), l = ref(false), r = ref("");
async function query() { if (!city.value.trim()) { ElMessage.warning("请输入城市名称"); return; } l.value = true; try { r.value = (await aiApi.packing(city.value, days.value, season.value)).data.answer; } catch { r.value = "生成失败"; } finally { l.value = false; } }
</script>
<style scoped>.ai-result { margin-top:16px;padding:16px;background:#fafbfc;border-radius:8px;line-height:1.8;white-space:pre-wrap; }</style>
