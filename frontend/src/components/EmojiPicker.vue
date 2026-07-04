<template>
  <Teleport to="body">
    <div class="emoji-picker-wrapper" :style="pickerStyle" v-click-outside="() => emit('close')">
      <div class="emoji-tabs">
        <span v-for="cat in categories" :key="cat.key" :class="['emoji-tab', { active: activeTab === cat.key }]" @click="activeTab = cat.key">{{ cat.icon }}</span>
        <span :class="['emoji-tab', { active: activeTab === 'sticker' }]" @click="activeTab = 'sticker'">🖼️</span>
      </div>

      <div v-if="activeTab !== 'sticker'" class="emoji-grid">
        <span v-for="e in currentEmojis" :key="e" class="emoji-item" @click="pick(e)" :title="e">{{ e }}</span>
      </div>

      <div v-if="activeTab === 'sticker'" class="sticker-grid">
        <div v-for="s in stickers" :key="s.id" class="sticker-item" @click="pickSticker(s)" :title="s.name">
          <img :src="s.url" :alt="s.name" />
          <span v-if="!s.builtin" class="sticker-del" @click.stop="delSticker(s.id)">✕</span>
        </div>
        <div v-if="!stickers.length" class="sticker-empty">暂无表情包，点击 + 上传</div>
        <label class="sticker-upload-btn" title="上传表情包">
          <span>+</span>
          <input type="file" accept="image/*" style="display:none" @change="onUpload" />
        </label>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { ElMessage } from "element-plus";

const props = defineProps<{ triggerEl?: HTMLElement | null }>();
const emit = defineEmits<{ pick: [emoji: string]; sticker: [url: string]; close: [] }>();

const vClickOutside = {
  mounted(el: any, binding: any) {
    el.__clickOutside = (e: MouseEvent) => {
      if (!el.contains(e.target as Node) && e.target !== props.triggerEl) binding.value();
    };
    setTimeout(() => document.addEventListener("click", el.__clickOutside), 0);
  },
  unmounted(el: any) {
    document.removeEventListener("click", el.__clickOutside);
  },
};

const pickerStyle = computed(() => {
  if (!props.triggerEl) return { position: "fixed", top: "100px", left: "100px" } as any;
  const rect = props.triggerEl.getBoundingClientRect();
  const h = 380;
  let top = rect.bottom + 4 + h > window.innerHeight ? rect.top - h - 4 : rect.bottom + 4;
  top = Math.max(4, Math.min(top, window.innerHeight - h - 4));
  const left = Math.max(4, Math.min(rect.right - 340, window.innerWidth - 344));
  return { position: "fixed", top: top + "px", left: left + "px" } as any;
});

const activeTab = ref("face");

const categories = [
  { key: "face", icon: "😀", emojis: "😀😃😄😁😆😅😂🤣😊😇🙂🙃😉😌😍🥰😘😗😙😚😋😛😜😝🤪🤨🧐🤓😎🤩🥳😏😒😞😔😟😕🙁😣😖😫😩🥺😢😭😤😠😡🤬🤯😳🥵🥶😱😨😰😥😓🤗🤔🤭🤫🤥😶😐😑😬🙄😯😦😧😮😲😴🤤😪😵🤐🤢🤮🤧😷🤒🤕🤑🤠😈👿👹👺🤡💩👻💀☠️👽👾🤖🎃😺😸😹😻😼😽🙀😿😾" },
  { key: "travel", icon: "✈️", emojis: "✈️🚀🚁🚂🚃🚄🚅🚆🚇🚈🚉🚊🚌🚍🚎🚏🚐🚑🚒🚓🚔🚕🚖🚗🚘🚙🚚🚛🚜🚲🛴🛵🏍️🚢⛵🛶🚤🛳️⛴️🏁🚥🚦🚧🗺️🏖️🏝️🏔️⛰️🌋🏕️🏗️🏘️🏙️🌆🌇🌉🏰🏯🗼🗽🏛️⛩️🕌🕍⛪💒🏩🏨🏦🏪🏫🏬🌄🌅🎡🎢🎠🏟️🎪" },
  { key: "food", icon: "🍔", emojis: "🍔🍟🍕🌭🥪🌮🌯🥗🥘🍝🍜🍲🍛🍣🍤🥟🍱🍘🍙🍚🍢🍡🍦🍧🍨🍩🍪🎂🍰🧁🥧🍫🍬🍭🍮🍯☕🍵🍶🍾🍷🍸🍹🍺🍻🥂🥃🍼🥛🍿🥚🍳🥓🥩🍗🍖🌽🍠🥔🧅🥐🍞🥖🧀🥨🥯🥞🧇🍇🍈🍉🍊🍋🍌🍍🥭🍎🍏🍐🍑🍒🍓🥝🍅🥥🥑🥦🥬🥒🌶️🌽🥕🧄🧅" },
  { key: "nature", icon: "🌸", emojis: "🌸🌺🌻🌹🌷💐🌾🍀🍁🍂🍃🌍🌎🌏🌊☀️🌤️⛅🌦️🌧️⛈️🌩️🌨️❄️🌈⭐🌟✨💫🔥💧💦☁️🌪️🌫️⛄☃️🌡️🌙🌚🌛🌜☀️🌝🌞🌗🌖🌕🌔🌓🌒🌑🎍🎋🍃🍂🍁🌿🌱🌵🌴🌳🌲" },
  { key: "sport", icon: "⚽", emojis: "⚽🏀🏈⚾🥎🎾🏐🏉🥏🎱🏓🏸🏒🏑🥍🏏🎿⛷️🏂🏋️🤸⛹️🏌️🏄🏊🚣🏇🚴🚵🎽🥇🥈🥉🏆🏅🎖️🎗️🎫🎟️🎪🤹🎭🎨🎬🎤🎧🎼🎹🥁🎷🎺🎸🎻🎲♟️🎯🎳🎮" },
  { key: "heart", icon: "❤️", emojis: "❤️🧡💛💚💙💜🖤🤍🤎💔❣️💕💞💓💗💖💘💝💟💌💋💯🔥💥💢💫💦💨💤💬🗨️🗯️💭🕳️👁️‍🗨️💀☠️💩🤡👹👺" },
  { key: "gesture", icon: "👋", emojis: "👋🤚🖐️✋🖖👌✌️🤞🤟🤘🤙👈👉👆🖕👇☝️👍👎✊👊🤛🤜👏🙌👐🤲🤝🙏✍️💅🤳💪🦵🦶👂👃🧠🦷👀👁️👅👄💋👣" },
  { key: "objects", icon: "💡", emojis: "💡🔦📕📗📘📙📚📖📝📁📂🗂️📅📆📊📈📉📋📌📍📎🖇️📏📐✂️🔒🔓🔑🗝️🔨🪓⛏️⚒️🛠️🗡️⚔️💣🔫🏹🛡️🔧🔩⚙️🗜️⚖️🔗⛓️🧰🧲⚗️🧪🧫🧬🔭🔬📡💉💊🩺🩹🩸🧬" },
];

const emojiMap: Record<string, string[]> = {};
categories.forEach(c => { emojiMap[c.key] = Array.from(c.emojis); });

const currentEmojis = computed(() => emojiMap[activeTab.value] || emojiMap["face"]);

const stickers = ref<any[]>([]);

function pick(emoji: string) { emit("pick", emoji); }

async function loadStickers() {
  try {
    const res = await fetch("/api/stickers");
    stickers.value = await res.json();
  } catch {}
}

function pickSticker(s: any) {
  emit("sticker", s.url);
  emit("close");
}

async function onUpload(e: Event) {
  const files = (e.target as HTMLInputElement).files;
  if (!files?.[0]) return;
  const file = files[0];
  const valid = ["image/jpeg","image/png","image/gif","image/webp"];
  if (!valid.includes(file.type)) { ElMessage.warning("仅支持 JPG、PNG、GIF、WebP"); return; }
  if (file.size > 5 * 1024 * 1024) { ElMessage.warning("大小不能超过 5MB"); return; }
  const fd = new FormData(); fd.append("file", file);
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch("/api/stickers/upload", { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: fd });
    const data = await res.json();
    if (res.ok) { stickers.value.push(data); ElMessage.success("表情包已添加"); }
    else { ElMessage.error(data.detail || "上传失败"); }
  } catch { ElMessage.error("上传失败"); }
  (e.target as HTMLInputElement).value = "";
}

async function delSticker(id: string) {
  try {
    const token = localStorage.getItem("token") || "";
    await fetch(`/api/stickers/${id}`, { method: "DELETE", headers: { Authorization: `Bearer ${token}` } });
    stickers.value = stickers.value.filter(s => s.id !== id);
    ElMessage.success("已删除");
  } catch { ElMessage.error("删除失败"); }
}

onMounted(loadStickers);
</script>

<style scoped>
.emoji-picker-wrapper { z-index: 9999; background: #fff; border: 1px solid #e0e0e0; border-radius: 10px; box-shadow: 0 4px 24px rgba(0,0,0,.15); width: 340px; max-height: 380px; display: flex; flex-direction: column; }
.emoji-tabs { display: flex; gap: 0; padding: 6px; border-bottom: 1px solid #f0f0f0; overflow-x: auto; }
.emoji-tab { flex: 1; min-width: 28px; text-align: center; padding: 6px 0; cursor: pointer; border-radius: 6px; font-size: 15px; transition: background .15s; }
.emoji-tab:hover,.emoji-tab.active { background: #f0f2ff; }
.emoji-grid { display: flex; flex-wrap: wrap; gap: 2px; padding: 8px; overflow-y: auto; flex: 1; }
.emoji-item { width: 32px; height: 32px; display: flex; align-items: center; justify-content: center; font-size: 20px; cursor: pointer; border-radius: 4px; transition: background .1s; }
.emoji-item:hover { background: #f0f2ff; transform: scale(1.2); }

.sticker-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; padding: 10px; overflow-y: auto; flex: 1; align-content: start; }
.sticker-empty { grid-column: 1/-1; padding: 20px; text-align: center; color: #999; font-size: 13px; }
.sticker-item { position: relative; cursor: pointer; border-radius: 10px; overflow: hidden; aspect-ratio: 1; background: #f5f5f5; transition: transform .15s; }
.sticker-item:hover { transform: scale(1.08); }
.sticker-item img { width: 100%; height: 100%; object-fit: contain; }
.sticker-del { position: absolute; top: 1px; right: 1px; width: 16px; height: 16px; background: rgba(255,0,0,.8); color: #fff; border-radius: 50%; font-size: 10px; display: flex; align-items: center; justify-content: center; opacity: 0; transition: opacity .15s; }
.sticker-item:hover .sticker-del { opacity: 1; }
.sticker-upload-btn { display: flex; align-items: center; justify-content: center; aspect-ratio: 1; border: 2px dashed #ddd; border-radius: 10px; cursor: pointer; color: #999; font-size: 32px; transition: all .15s; background: #fafafa; }
.sticker-upload-btn:hover { border-color: #7c3aed; color: #7c3aed; background: #f5f3ff; }
</style>
