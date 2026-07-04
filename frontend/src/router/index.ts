import { createRouter, createWebHashHistory } from "vue-router";

const routes = [
  { path: "/", redirect: "/home" },
  { path: "/login", name: "Login", component: () => import("../views/Login.vue") },
  { path: "/register", name: "Register", component: () => import("../views/Register.vue") },
  {
    path: "/",
    component: () => import("../views/Layout.vue"),
    children: [
      { path: "home", name: "Home", component: () => import("../views/Home.vue"), meta: { title: "首页" } },
      { path: "weather", name: "Weather", component: () => import("../views/Weather.vue"), meta: { title: "天气查询" } },
      { path: "budget", name: "Budget", component: () => import("../views/Budget.vue"), meta: { title: "预算估算" } },
      { path: "packing", name: "Packing", component: () => import("../views/Packing.vue"), meta: { title: "打包清单" } },
      { path: "itinerary", name: "Itinerary", component: () => import("../views/Itinerary.vue"), meta: { title: "行程助手" } },
      { path: "food", name: "Food", component: () => import("../views/Food.vue"), meta: { title: "美食雷达" } },
      { path: "chat", name: "Chat", component: () => import("../views/Chat.vue"), meta: { title: "AI助手" } },
      { path: "translate", name: "Translate", component: () => import("../views/Translation.vue"), meta: { title: "实时翻译" } },
      { path: "visa", name: "Visa", component: () => import("../views/Visa.vue"), meta: { title: "签证查询" } },
      { path: "toolbox", name: "Toolbox", component: () => import("../views/Toolbox.vue"), meta: { title: "万能工具箱" } },
      { path: "calendar", name: "Calendar", component: () => import("../views/Calendar.vue"), meta: { title: "旅行日历" } },
      { path: "emergency", name: "Emergency", component: () => import("../views/Emergency.vue"), meta: { title: "紧急求助" } },
      { path: "cities", name: "Cities", component: () => import("../views/Cities.vue"), meta: { title: "城市导览" } },
      { path: "city/:id", name: "CityDetail", component: () => import("../views/CityDetail.vue"), meta: { title: "城市详情" } },
      { path: "attractions", name: "Attractions", component: () => import("../views/Attractions.vue"), meta: { title: "景点导览" } },
      { path: "attraction/:id", name: "AttractionDetail", component: () => import("../views/AttractionDetail.vue"), meta: { title: "景点详情" } },
      { path: "notes", name: "Notes", component: () => import("../views/Notes.vue"), meta: { title: "游记分享" } },
      { path: "knowledge", name: "Knowledge", component: () => import("../views/Knowledge.vue"), meta: { title: "知识库" } },
      { path: "favorites", name: "Favorites", component: () => import("../views/Favorites.vue"), meta: { title: "我的收藏" } },
      { path: "settings", name: "Settings", component: () => import("../views/Settings.vue"), meta: { title: "个人设置" } },
      { path: "admin", name: "Admin", component: () => import("../views/Admin.vue"), meta: { title: "管理后台" } },
      { path: "profile", name: "Profile", component: () => import("../views/Profile.vue"), meta: { title: "个人主页" } },
    ],
  },
];

const router = createRouter({
  history: createWebHashHistory(),
  routes,
});

// Auth guard
router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem("token");
  const user = JSON.parse(localStorage.getItem("user") || "null");

  if (to.path === "/login" || to.path === "/register") {
    if (token) return next("/home");
    return next();
  }

  if (!token && to.path !== "/login" && to.path !== "/register") {
    return next("/login");
  }

  if (to.path === "/admin" && user?.role !== "admin") {
    return next("/home");
  }

  next();
});

export default router;
