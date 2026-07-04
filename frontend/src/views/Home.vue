<template>
  <div>
    <div class="hero-banner">
      <h1>探索世界，从这里开始</h1>
      <p>智能规划你的每一次旅行 · AI 驱动的个性化旅游助手</p>
      <el-button type="primary" size="large" @click="$router.push('/chat')">🤖 开始对话规划</el-button>
    </div>

    <h3 style="margin:20px 0 12px;">🧠 AI 智能工具</h3>
    <Skeleton v-if="loading" :count="4" />
    <template v-else>
    <el-row :gutter="14">
      <el-col :span="6" v-for="card in toolCards" :key="card.path" style="margin-bottom:14px;">
        <div class="tool-card" @click="$router.push(card.path)" :style="{ '--card-color': card.color }">
          <div class="card-icon">{{ card.icon }}</div>
          <div class="card-body">
            <h4>{{ card.title }}</h4>
            <p class="card-desc">{{ card.desc }}</p>
            <p class="card-tech">⚙ {{ card.tech }}</p>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top:8px;">
      <el-col :span="12">
        <el-card header="热门城市" shadow="hover">
          <div style="display:flex;flex-wrap:wrap;gap:6px;">
            <el-tag v-for="c in cities" :key="c.id" @click="$router.push(`/city/${c.id}`)" style="cursor:pointer;" type="info" effect="plain">
              {{ c.name }}
            </el-tag>
          </div>
          <p v-if="cities.length === 0" style="color:#999;">加载中...</p>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card header="最新游记" shadow="hover">
          <div v-for="n in notes.slice(0, 4)" :key="n.id" class="note-item" @click="$router.push('/notes')">
            <span class="note-title">{{ n.title }}</span>
            <span class="note-author">{{ n.username }}</span>
          </div>
          <p v-if="notes.length === 0" style="color:#999;">暂无游记</p>
        </el-card>
      </el-col>
    </el-row>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { cityApi, contentApi } from "../api";
import Skeleton from "../components/Skeleton.vue";

const cities = ref<any[]>([]);
const notes = ref<any[]>([]);
const loading = ref(true);

const toolCards = [
  { path: "/chat", title: "AI 旅行助手", desc: "DeepSeek 大模型驱动，多轮对话记忆，流式思考输出", tech: "DeepSeek Chat API + localStorage", icon: "🤖", color: "#667eea" },
  { path: "/weather", title: "天气查询", desc: "全球城市实时天气 + 7天预报 + 逐时预报", tech: "和风天气 API + Open-Meteo 全球气象", icon: "🌤️", color: "#f59e0b" },
  { path: "/budget", title: "预算规划", desc: "输入预算金额，AI 自动分配费用并推荐路线", tech: "DeepSeek 预算分析 + Markdown 表格", icon: "💰", color: "#22c55e" },
  { path: "/packing", title: "打包清单", desc: "根据目的地、天数、季节自动生成行李清单", tech: "DeepSeek 场景化推荐引擎", icon: "🧳", color: "#3b82f6" },
  { path: "/itinerary", title: "行程助手", desc: "AI 生成每日详细游玩路线，含时间安排", tech: "DeepSeek 路线规划 + 景点数据库", icon: "🗺️", color: "#8b5cf6" },
  { path: "/food", title: "美食雷达", desc: "推荐当地必吃美食、代表菜品、餐厅", tech: "DeepSeek 美食知识图谱", icon: "🍜", color: "#ef4444" },
  { path: "/translate", title: "实时翻译", desc: "12 种语言即时互译，支持长文本", tech: "DeepSeek 多语言翻译模型", icon: "🌐", color: "#06b6d4" },
  { path: "/visa", title: "签证查询", desc: "查询目的地签证类型、流程、费用、材料", tech: "DeepSeek 签证政策库 + 表格输出", icon: "🛂", color: "#f97316" },
  { path: "/toolbox", title: "万能工具箱", desc: "汇率换算/时区/拍照/购物/健康/交通 8合1", tech: "frankfurter 实时汇率 + AI 多工具", icon: "🧰", color: "#ec4899" },
  { path: "/knowledge", title: "智能知识库", desc: "上传 PDF/TXT/DOCX，AI 基于文档精准问答", tech: "LangChain + FAISS 向量检索 + RAG", icon: "📚", color: "#14b8a6" },
  { path: "/calendar", title: "旅行日历", desc: "查询目的地最佳旅行时间、节日和活动", tech: "DeepSeek 旅游季节分析 + 节日数据库", icon: "📅", color: "#a855f7" },
  { path: "/emergency", title: "紧急求助", desc: "目的地紧急电话、大使馆、医院等安全信息", tech: "DeepSeek 安全信息检索 + 表格输出", icon: "🆘", color: "#dc2626" },
];

onMounted(async () => {
  try {
    const [cRes, nRes] = await Promise.all([cityApi.list(), contentApi.notes()]);
    cities.value = cRes.data.slice(0, 8);
    notes.value = nRes.data?.items || nRes.data || [];
  } catch {} finally { loading.value = false; }
});
</script>

<style scoped>
.hero-banner {
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 40%, #0f3460 100%);
  color: #fff; border-radius: 20px; padding: 56px 32px; text-align: center;
  position: relative; overflow: hidden;
}
.hero-banner::before {
  content: ''; position: absolute; top: -50%; right: -20%; width: 400px; height: 400px;
  background: radial-gradient(circle, rgba(100,181,246,.15) 0%, transparent 70%);
  border-radius: 50%;
}
.hero-banner::after {
  content: ''; position: absolute; bottom: -30%; left: -10%; width: 300px; height: 300px;
  background: radial-gradient(circle, rgba(225,190,231,.12) 0%, transparent 70%);
  border-radius: 50%;
}
.hero-banner h1 { font-size: 34px; margin-bottom: 10px; font-weight: 800; position: relative; z-index: 1; }
.hero-banner p { opacity: 0.7; margin-bottom: 24px; font-size: 15px; position: relative; z-index: 1; }
.hero-banner .el-button { position: relative; z-index: 1; border-radius: 12px !important; padding: 12px 32px !important; font-size: 16px !important; }

.tool-card {
  cursor: pointer; border-radius: 16px; padding: 22px 18px;
  background: #fff; border: 1px solid #eef0f5;
  transition: all .3s cubic-bezier(.4,0,.2,1); height: 100%;
  display: flex; gap: 14px; align-items: flex-start;
  position: relative; overflow: hidden;
}
.tool-card::before {
  content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px;
  background: var(--card-color); opacity: 0; transition: opacity .3s;
}
.tool-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 32px rgba(0,0,0,.1);
  border-color: var(--card-color);
}
.tool-card:hover::before { opacity: 1; }
.card-icon { width: 48px; height: 48px; border-radius: 14px; display: flex; align-items: center; justify-content: center; font-size: 26px; background: linear-gradient(135deg, color-mix(in srgb, var(--card-color) 20%, #fff), color-mix(in srgb, var(--card-color) 8%, #fff)); flex-shrink: 0; }
.card-body h4 { margin: 0 0 4px; font-size: 15px; color: #1a1a2e; font-weight: 600; }
.card-desc { margin: 0 0 8px; font-size: 12px; color: #888; line-height: 1.5; }
.card-tech { margin: 0; font-size: 10px; color: #aaa; background: #f8f9ff; padding: 4px 10px; border-radius: 20px; display: inline-block; font-weight: 500; }

.note-item { padding: 8px 0; border-bottom: 1px solid #f5f5f5; cursor: pointer; display: flex; justify-content: space-between; align-items: center; }
.note-item:last-child { border-bottom: none; }
.note-title { font-weight: 600; font-size: 13px; }
.note-author { color: #999; font-size: 12px; }
</style>
