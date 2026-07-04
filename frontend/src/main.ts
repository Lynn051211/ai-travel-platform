import { createApp } from "vue";
import { createPinia } from "pinia";
import ElementPlus from "element-plus";
import * as ElementPlusIconsVue from "@element-plus/icons-vue";
import "element-plus/dist/index.css";
import zhCn from "element-plus/dist/locale/zh-cn.mjs";

import App from "./App.vue";
import router from "./router";
import "./styles/global.css";

const app = createApp(App);

// Register all Element Plus icons globally
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component);
}

app.use(createPinia());
app.use(router);
app.use(ElementPlus, { locale: zhCn });

// Click-outside directive
app.directive("click-outside", {
  mounted(el: any, binding: any) {
    el._clickOutside = (e: MouseEvent) => {
      if (!(el === e.target || el.contains(e.target))) binding.value(e);
    };
    document.addEventListener("click", el._clickOutside, true);
  },
  unmounted(el: any) {
    document.removeEventListener("click", el._clickOutside, true);
  },
});

app.mount("#app");
