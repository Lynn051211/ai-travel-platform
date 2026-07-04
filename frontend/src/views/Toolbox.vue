<template>
  <div>
    <h3 style="margin-bottom:16px;">🧰 万能工具箱</h3>
    <el-card>
      <el-tabs v-model="tool">
        <el-tab-pane v-for="t in tabs" :key="t.key" :label="t.icon + ' ' + t.label" :name="t.key">
          <el-form :inline="true">
            <el-form-item v-if="t.amount" label="金额"><el-input-number v-model="amount" :min="1" style="width:130px" /></el-form-item>
            <el-form-item v-if="t.fromCur" label="从"><el-select v-model="fromC" teleported style="width:100px"><el-option v-for="c in currencies" :key="c" :label="c" :value="c" /></el-select></el-form-item>
            <el-form-item v-if="t.toCur" label="到"><el-select v-model="toC" teleported style="width:100px"><el-option v-for="c in currencies" :key="c" :label="c" :value="c" /></el-select></el-form-item>
            <el-form-item v-if="t.dest" label="目的地"><el-input v-model="dest" :placeholder="t.destPh" style="width:160px" /></el-form-item>
            <el-form-item v-if="t.fromCity" label="出发地"><el-input v-model="fromCity" placeholder="如：北京" style="width:160px" /></el-form-item>
            <el-form-item v-if="t.lang" label="语言"><el-input v-model="lang" placeholder="如：日语" style="width:140px" /></el-form-item>
            <el-form-item v-if="t.style" label="风格"><el-radio-group v-model="photoStyle"><el-radio-button v-for="s in ['综合','人像','风景','街拍','美食']" :key="s" :value="s">{{ s }}</el-radio-button></el-radio-group></el-form-item>
            <el-form-item v-if="t.pref" label="偏好"><el-radio-group v-model="shopPref"><el-radio-button v-for="s in ['综合','奢侈品','美妆','特产','数码']" :key="s" :value="s">{{ s }}</el-radio-button></el-radio-group></el-form-item>
            <el-form-item v-if="t.season" label="季节"><el-radio-group v-model="hSeason"><el-radio-button v-for="s in ['春季','夏季','秋季','冬季']" :key="s" :value="s">{{ s }}</el-radio-button></el-radio-group></el-form-item>
            <el-form-item v-if="t.fromArea" label="出发区域"><el-input v-model="fromArea" placeholder="如：素万那普机场" style="width:180px" /></el-form-item>
            <el-form-item><el-button type="primary" @click="run(t.key, t.params())" :loading="loading[t.key]">{{ t.btn }}</el-button></el-form-item>
          </el-form>
          <div v-if="results[t.key]" class="result-wrapper"><span class="result-clear" @click="results[t.key]=''">✕</span><div v-html="marked.parse(results[t.key])" class="ai-result" /></div>
          <el-empty v-if="!results[t.key] && !loading[t.key]" :description="t.emptyDesc" />
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from "vue"; import { aiApi } from "../api"; import { marked } from "marked"; import { ElMessage } from "element-plus";

const tool = ref("exchange");
const loading = reactive<Record<string, boolean>>({ exchange: false, culture: false, emergency: false, timezone: false, photo: false, shopping: false, health: false, transport: false });
const results = reactive<Record<string, string>>({ exchange: "", culture: "", emergency: "", timezone: "", photo: "", shopping: "", health: "", transport: "" });
const dest = ref(""), amount = ref(1000), fromC = ref("CNY"), toC = ref("USD");
const lang = ref(""), fromCity = ref("北京"), photoStyle = ref("综合"), shopPref = ref("综合");
const hSeason = ref("春季"), fromArea = ref("");
const currencies = ["CNY","USD","EUR","JPY","KRW","GBP","AUD","CAD","HKD","TWD","THB","VND","SGD","MYR","IDR","PHP","CHF","NZD"];

const tabs = [
  { key: "exchange", label: "汇率换算", icon: "💱", btn: "换算", amount: true, fromCur: true, toCur: true, emptyDesc: "输入金额和币种，查看实时汇率",
    params: () => ({ amount: String(amount.value), from_currency: fromC.value, to_currency: toC.value }) },
  { key: "culture", label: "文化习俗", icon: "🎭", btn: "查询习俗", dest: true, destPh: "如：泰国", emptyDesc: "输入目的地，了解当地文化习俗",
    params: () => ({ destination: dest.value }) },
  { key: "emergency", label: "紧急用语", icon: "🆘", btn: "查询", dest: true, destPh: "如：日本", lang: true, emptyDesc: "输入目的地，获取紧急用语和求救指南",
    params: () => ({ destination: dest.value, language: lang.value }) },
  { key: "timezone", label: "时区转换", icon: "🕐", btn: "查时差", dest: true, destPh: "如：纽约", fromCity: true, emptyDesc: "输入出发地和目的地，查看时差信息",
    params: () => ({ from_city: fromCity.value, destination: dest.value }) },
  { key: "photo", label: "拍照攻略", icon: "📸", btn: "找机位", dest: true, destPh: "如：巴黎", style: true, emptyDesc: "输入目的地和风格，获取拍照攻略",
    params: () => ({ destination: dest.value, style: photoStyle.value }) },
  { key: "shopping", label: "购物指南", icon: "🛍️", btn: "查攻略", dest: true, destPh: "如：香港", pref: true, emptyDesc: "输入目的地，获取购物攻略",
    params: () => ({ destination: dest.value, preference: shopPref.value }) },
  { key: "health", label: "旅行健康", icon: "🏥", btn: "查健康建议", dest: true, destPh: "如：印度", season: true, emptyDesc: "输入目的地和季节，获取健康建议",
    params: () => ({ destination: dest.value, season: hSeason.value }) },
  { key: "transport", label: "交通攻略", icon: "🚕", btn: "查交通", dest: true, destPh: "如：曼谷", fromArea: true, emptyDesc: "输入目的地，获取交通攻略",
    params: () => ({ destination: dest.value, from_area: fromArea.value }) },
];

async function run(t: string, params: Record<string, string>) {
  const needsDest = ["culture","emergency","timezone","photo","shopping","health","transport"];
  if (needsDest.includes(t) && !dest.value.trim()) { ElMessage.warning("请输入目的地"); return; }

  loading[t] = true;
  try {
    const merged: Record<string, string> = { tool: t };
    for (const [k, v] of Object.entries(params)) {
      merged[k] = v || "";
    }
    if (!merged["destination"]) merged["destination"] = "当地";
    if (!merged["from_city"]) merged["from_city"] = "北京";
    if (!merged["language"]) merged["language"] = "当地语言";
    if (!merged["from_area"]) merged["from_area"] = "市中心";
    if (!merged["season"]) merged["season"] = "春季";
    if (!merged["style"]) merged["style"] = "综合";
    if (!merged["preference"]) merged["preference"] = "综合";
    const { data } = await aiApi.toolbox(merged);
    results[t] = data.answer;
  } catch { results[t] = "查询失败"; }
  finally { loading[t] = false; }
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
