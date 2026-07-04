<template>
  <div style="height:100vh;display:flex;flex-direction:column;">
    <header class="travel-header">
      <button class="menu-toggle" @click="sidebarOpen = !sidebarOpen">☰</button>
      <span class="logo">☁️ 云游</span>
      <div class="user-info">
        <div class="header-search">
          <el-input v-model="searchText" placeholder="搜索游记/城市/景点..." size="small" style="width:200px;" @keyup.enter="doSearch" :prefix-icon="Search" />
        </div>
        <el-badge :value="notifCount" :hidden="!notifCount" :max="99">
          <el-button text @click="toggleNotifs" style="color:#fff;font-size:18px;">🔔</el-button>
        </el-badge>
        <el-button text @click="toggleDark" style="color:#fff;font-size:16px;">{{ isDark ? '☀️' : '🌙' }}</el-button>
        <img v-if="store.user?.avatar_url" :src="store.user.avatar_url" class="header-avatar" @click="$router.push('/profile')" style="cursor:pointer;" title="个人主页" />
        <span>{{ store.user?.nickname || store.user?.username }}</span>
        <el-tag v-if="store.isAdmin" type="warning" size="small">管理员</el-tag>
        <el-button text @click="$router.push('/settings')" style="color:#fff;">设置</el-button>
        <el-button text @click="store.logout(); $router.push('/login')" style="color:#fff;">退出</el-button>
      </div>
    </header>
    <!-- Notification dropdown -->
    <div v-if="showNotifs" class="notif-dropdown" @click.stop>
      <div class="notif-header">
        <b>消息通知</b>
        <div style="display:flex;gap:8px;align-items:center;">
          <span v-if="notifCount">{{ notifCount }} 条未读</span>
          <el-button v-if="notifCount" text size="small" type="primary" @click="markAllRead">全部已读</el-button>
        </div>
      </div>
      <div v-if="notifications.length===0" class="notif-empty">暂无通知</div>
      <div v-for="n in notifications" :key="n.id" class="notif-item" :class="{unread:!n.read}">
        <span>{{ n.type==='like'?'❤️':'💬' }}</span>
        <span>{{ n.content }}</span>
        <span style="font-size:10px;color:#999;">{{ n.time }}</span>
      </div>
    </div>
    <div class="travel-layout">
      <div class="sidebar-overlay" :class="{ show: sidebarOpen }" @click="sidebarOpen = false" />
      <aside class="travel-sidebar" :class="{ open: sidebarOpen }">
        <div class="sidebar-group">浏览探索</div>
        <div v-for="item in browseItems" :key="item.path" class="sidebar-item" :class="{ active: $route.path === item.path }" @click="$router.push(item.path)">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </div>
        <div class="sidebar-group">智能工具</div>
        <div v-for="item in toolItems" :key="item.path" class="sidebar-item" :class="{ active: $route.path === item.path }" @click="$router.push(item.path)">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </div>
        <div class="sidebar-group">社区</div>
        <div v-for="item in communityItems" :key="item.path" class="sidebar-item" :class="{ active: $route.path === item.path }" @click="$router.push(item.path)">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </div>
        <div v-if="store.isAdmin" class="sidebar-group">管理</div>
        <div v-if="store.isAdmin" class="sidebar-item" :class="{ active: $route.path === '/admin' }" @click="$router.push('/admin')">
          <el-icon><Setting /></el-icon>
          <span>管理后台</span>
        </div>
      </aside>
      <main class="travel-main" ref="mainRef">
        <router-view v-slot="{ Component }">
          <keep-alive :exclude="['Login','Register']">
            <component :is="Component" />
          </keep-alive>
        </router-view>
        <div class="back-to-top" :class="{ visible: showTopBtn }" @click="scrollToTop">⬆</div>
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from "vue";
import { useUserStore } from "../stores/user";
import { Sunny, Money, Suitcase, MapLocation, Food, Location, Notebook, Collection, HomeFilled, Setting, ChatDotRound, Tickets, CreditCard, Switch, Search } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";

const store = useUserStore();
const sidebarOpen = ref(false);
const searchText = ref("");
const showNotifs = ref(false);
const notifCount = ref(0);
const notifications = ref<any[]>([]);
const isDark = ref(false);

function toggleDark() {
  isDark.value = !isDark.value;
  document.body.classList.toggle("dark", isDark.value);
  localStorage.setItem("theme", isDark.value ? "dark" : "light");
}

function toggleNotifs() {
  showNotifs.value = !showNotifs.value;
  if (showNotifs.value) fetchNotifs();
}

async function markAllRead() {
  try {
    const token = localStorage.getItem("token") || "";
    await fetch("/api/ai/notifications/read-all", { method: "PUT", headers: { Authorization: `Bearer ${token}` } });
    notifCount.value = 0;
    notifications.value = notifications.value.map(n => ({ ...n, read: true }));
  } catch {}
}

async function doSearch() {
  if (!searchText.value.trim()) return;
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch(`/api/ai/search?q=${encodeURIComponent(searchText.value)}`, { headers: { Authorization: `Bearer ${token}` } });
    const data = await res.json();
    if (data.results?.length) {
      const r = data.results[0];
      if (r.type === 'city') window.location.hash = `#/city/${r.id}`;
      else if (r.type === 'attraction') window.location.hash = `#/attraction/${r.id}`;
      else if (r.type === 'note') window.location.hash = `#/notes`;
      ElMessage.success(`找到 ${data.results.length} 条结果`);
    } else { ElMessage.info("未找到结果"); }
  } catch {}
}

async function fetchNotifs() {
  if (!store.user) return;
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch("/api/ai/notifications", { headers: { Authorization: `Bearer ${token}` } });
    const data = await res.json();
    notifications.value = data;
    notifCount.value = data.filter((n: any) => !n.read).length;
  } catch {}
}
setInterval(fetchNotifs, 30000);
fetchNotifs();

// Init dark mode
const savedTheme = localStorage.getItem("theme") || "light";
isDark.value = savedTheme === "dark";
if (savedTheme === "dark") document.body.classList.add("dark");

const mainRef = ref<HTMLElement>();
const showTopBtn = ref(false);

function onScroll() {
  const el = mainRef.value || document.querySelector('.travel-main');
  showTopBtn.value = (el?.scrollTop || 0) > 400;
}
function scrollToTop() {
  const el = mainRef.value || document.querySelector('.travel-main');
  el?.scrollTo({ top: 0, behavior: 'smooth' });
}
onMounted(() => {
  const el = mainRef.value || document.querySelector('.travel-main');
  el?.addEventListener('scroll', onScroll);
});
onUnmounted(() => {
  const el = mainRef.value || document.querySelector('.travel-main');
  el?.removeEventListener('scroll', onScroll);
});

const toolItems = [
  { path: "/chat", label: "AI助手", icon: ChatDotRound },
  { path: "/weather", label: "天气查询", icon: Sunny },
  { path: "/budget", label: "预算估算", icon: Money },
  { path: "/packing", label: "打包清单", icon: Suitcase },
  { path: "/itinerary", label: "行程助手", icon: MapLocation },
  { path: "/food", label: "美食雷达", icon: Food },
  { path: "/translate", label: "实时翻译", icon: Tickets },
  { path: "/visa", label: "签证查询", icon: CreditCard },
  { path: "/toolbox", label: "万能工具箱", icon: Switch },
  { path: "/calendar", label: "旅行日历", icon: Tickets },
  { path: "/emergency", label: "紧急求助", icon: CreditCard },
];
const browseItems = [
  { path: "/home", label: "首页", icon: HomeFilled },
  { path: "/cities", label: "城市导览", icon: Location },
  { path: "/attractions", label: "景点导览", icon: MapLocation },
];
const communityItems = [
  { path: "/notes", label: "游记分享", icon: Notebook },
  { path: "/knowledge", label: "知识库", icon: Collection },
  { path: "/favorites", label: "我的收藏", icon: Collection },
  { path: "/profile", label: "个人主页", icon: HomeFilled },
];
</script>
