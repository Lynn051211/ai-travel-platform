<template>
  <div style="display:flex;height:calc(100vh - 140px);gap:0;">
    <!-- Conversation sidebar -->
    <div class="chat-sidebar">
      <el-button type="primary" @click="newChat" style="width:100%;margin-bottom:8px;">+ 新对话</el-button>
      <div class="conv-list">
        <div v-for="(conv, i) in conversations" :key="conv.id"
          :class="['conv-item', { active: conv.id === activeConv }]"
          @click="switchChat(conv.id)">
          <span class="conv-title">{{ conv.title }}</span>
          <el-button text size="small" class="conv-del" @click.stop="delConv(conv.id)">✕</el-button>
        </div>
      </div>
    </div>

    <!-- Chat main -->
    <div class="chat-main">
      <div class="chat-messages" ref="msgBox">
        <div v-if="currentMessages.length === 0" class="chat-welcome">
          <div class="welcome-icon">✈️</div>
          <h4>你好！我是你的专属旅行规划师</h4>
          <p>告诉我你的目的地、预算和时间，我来帮你规划完美旅程</p>
          <div class="quick-prompts">
            <el-tag v-for="p in quickPrompts" :key="p" class="prompt-tag" @click="send(p)">{{ p }}</el-tag>
          </div>
        </div>

        <div v-for="(m, i) in currentMessages" :key="i" :class="['msg-row', m.role]">
          <div class="msg-avatar">
            <img v-if="m.role === 'user' && store.user?.avatar_url" :src="store.user.avatar_url" class="user-avatar-img" />
            <span v-else>{{ m.role === 'user' ? '👤' : '🤖' }}</span>
          </div>
          <div class="msg-content">
            <div class="msg-bubble" v-html="marked.parse(m.content)" />
            <el-button v-if="m.role === 'assistant' && !loading" class="regenerate-btn" text size="small" @click="regenerate(i)">
              🔄 重新生成
            </el-button>
          </div>
        </div>

        <div v-if="loading" class="msg-row assistant">
          <div class="msg-avatar">🤖</div>
          <div class="msg-bubble typing"><span></span><span></span><span></span></div>
        </div>
      </div>

      <div class="chat-input">
        <div style="position:relative;">
          <el-button @click="emojiOpen = !emojiOpen" size="large" :disabled="loading">😊</el-button>
          <EmojiPicker v-if="emojiOpen" @pick="insertEmoji" @close="emojiOpen = false" />
        </div>
        <el-input v-model="input" placeholder="输入你的旅行需求…" @keyup.enter="send(input)" :disabled="loading" size="large" />
        <el-button type="primary" @click="send(input)" :loading="loading" size="large">发送</el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, onMounted } from "vue";
import { useUserStore } from "../stores/user";
import { aiApi } from "../api";
import { marked } from "marked";
import EmojiPicker from "../components/EmojiPicker.vue";

interface Conv { id: string; title: string; messages: { role: string; content: string }[]; sessionId: string; }
interface Msg { role: string; content: string; }

const store = useUserStore();
const STORAGE_KEY = "travel_chat_conversations";

const conversations = ref<Conv[]>([]);
const activeConv = ref("");
const input = ref("");
const loading = ref(false);
const emojiOpen = ref(false);
const msgBox = ref<HTMLElement>();

function insertEmoji(emoji: string) {
  input.value += emoji;
  emojiOpen.value = false;
}

const currentConv = computed(() => conversations.value.find(c => c.id === activeConv.value));
const currentMessages = computed(() => currentConv.value?.messages || ([] as Msg[]));

const quickPrompts = [
  "我想去成都，3天2晚，预算2000元",
  "推荐一个适合情侣的浪漫旅行地",
  "帮我规划5天云南自由行",
  "三亚亲子游，5天，有什么建议？",
  "西安3日游，主要看历史古迹",
];

const tips = [
  "你想问我什么呀？打字告诉我嘛～","别光点发送呀，说说你想去哪玩？",
  "嗯？不说话我怎么帮你呢～","想去哪旅行？直接告诉我就行！",
  "喂？在吗？把你想去的地方打出来呀～","我是旅行助手，你得告诉我目的地呀！",
  "空白的消息我可猜不透哦，打几个字吧～","有什么旅行计划？说来听听！",
  "别害羞嘛，想去哪直接说～","我能帮你规划行程、查天气、算预算，试试看？",
  "不说话的话，我给你推荐个地方？比如成都、三亚？","发送之前...是不是忘了打字？",
  "你心里想去哪，手就打出来嘛～",
];

onMounted(() => {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) conversations.value = JSON.parse(raw);
  } catch {}
  if (conversations.value.length === 0) newChat();
  else activeConv.value = conversations.value[0].id;
});

function save() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(conversations.value));
}

function newChat() {
  const conv: Conv = {
    id: "conv_" + Date.now(),
    title: "新对话",
    messages: [],
    sessionId: "chat_" + Date.now(),
  };
  conversations.value.unshift(conv);
  activeConv.value = conv.id;
  save();
}

function switchChat(id: string) { activeConv.value = id; }

function delConv(id: string) {
  conversations.value = conversations.value.filter(c => c.id !== id);
  if (activeConv.value === id) {
    activeConv.value = conversations.value[0]?.id || "";
    if (!activeConv.value) newChat();
  }
  save();
}

async function send(msg: string) {
  const text = msg.trim();
  if (loading.value) return;
  if (!text) {
    const conv = currentConv.value;
    if (conv) { conv.messages.push({ role: "assistant", content: tips[Math.floor(Math.random() * tips.length)] }); save(); }
    await scrollBottom();
    return;
  }
  const conv = currentConv.value;
  if (!conv) return;
  conv.messages.push({ role: "user", content: text });
  if (conv.title === "新对话") conv.title = text.slice(0, 20);
  input.value = "";
  loading.value = true;
  save();
  await scrollBottom();
  await chatRequest(text);
}

async function chatRequest(text: string) {
  const conv = currentConv.value;
  if (!conv) return;
  // Add placeholder
  conv.messages.push({ role: "assistant", content: "💭 思考中..." });
  save();
  await scrollBottom();

  try {
    const { data } = await aiApi.chat(text, conv.sessionId);
    const fullText = data.reply || "抱歉，服务暂时不可用。";
    // Stream words into the placeholder
    const idx = conv.messages.length - 1;
    const words = fullText.split("");
    const chunkSize = Math.max(1, Math.floor(words.length / 40)); // ~40 steps
    for (let i = 0; i < words.length; i += chunkSize) {
      conv.messages[idx].content = fullText.slice(0, i + chunkSize) + (i + chunkSize < words.length ? " ▌" : "");
      save();
      await new Promise(r => setTimeout(r, 20));
    }
    conv.messages[idx].content = fullText;
  } catch {
    const idx = conv.messages.length - 1;
    if (conv.messages[idx]?.content === "💭 思考中...") {
      conv.messages[idx].content = "抱歉，服务暂时不可用，请稍后重试。";
    }
  } finally {
    loading.value = false;
    save();
    await scrollBottom();
  }
}

async function regenerate(i: number) {
  if (loading.value) return;
  const conv = currentConv.value;
  if (!conv) return;
  let userText = "";
  let idx = i - 1;
  while (idx >= 0) {
    if (conv.messages[idx].role === "user") { userText = conv.messages[idx].content; break; }
    idx--;
  }
  if (!userText) return;
  conv.messages.splice(i, 1);
  save();
  loading.value = true;
  await chatRequest(userText);
}

async function scrollBottom() {
  await nextTick();
  if (msgBox.value) msgBox.value.scrollTop = msgBox.value.scrollHeight;
}
</script>

<style scoped>
.chat-sidebar { width:200px;border-right:1px solid #ebeef5;padding:12px;overflow-y:auto;flex-shrink:0;background:#fafafa; }
.conv-list { margin-top:4px; }
.conv-item { padding:8px 10px;cursor:pointer;border-radius:6px;margin-bottom:2px;display:flex;justify-content:space-between;align-items:center;font-size:13px; }
.conv-item:hover,.conv-item.active { background:#e8f0fe;color:#409eff; }
.conv-title { overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1; }
.conv-del { opacity:0;color:#999; }
.conv-item:hover .conv-del { opacity:1; }
.chat-main { flex:1;display:flex;flex-direction:column;max-width:750px; }
.chat-messages { flex:1;overflow-y:auto;padding:16px 20px; }
.chat-welcome { text-align:center;padding:40px 20px; }
.welcome-icon { font-size:56px;margin-bottom:12px; }
.chat-welcome h4 { margin:8px 0;color:#333; }
.chat-welcome p { color:#999;margin-bottom:20px; }
.quick-prompts { display:flex;flex-wrap:wrap;gap:8px;justify-content:center; }
.prompt-tag { cursor:pointer;font-size:13px; }
.prompt-tag:hover { background:#409eff;color:#fff;border-color:#409eff; }
.msg-row { display:flex;gap:10px;margin-bottom:16px; }
.msg-row.user { flex-direction:row-reverse; }
.msg-avatar { width:36px;height:36px;border-radius:50%;background:#f0f0f0;display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0;overflow:hidden; }
.user-avatar-img { width:100%;height:100%;object-fit:cover;border-radius:50%; }
.msg-content { display:flex;flex-direction:column; }
.msg-row.user .msg-content { align-items:flex-end; }
.msg-row.assistant .msg-content { align-items:flex-start; }
.msg-bubble { max-width:75%;padding:12px 16px;border-radius:12px;line-height:1.7;font-size:14px; }
.msg-row.user .msg-bubble { background:#409eff;color:#fff;border-bottom-right-radius:4px; }
.msg-row.assistant .msg-bubble { background:#f5f5f5;border-bottom-left-radius:4px; }
.regenerate-btn { margin-top:4px;color:#999;font-size:12px; }
.regenerate-btn:hover { color:#409eff; }
.typing { display:flex;gap:4px;align-items:center;padding:16px 20px; }
.typing span { width:8px;height:8px;border-radius:50%;background:#bbb;animation:typing 1.4s infinite; }
.typing span:nth-child(2) { animation-delay:.2s; }
.typing span:nth-child(3) { animation-delay:.4s; }
@keyframes typing { 0%,60%,100% { opacity:.3; } 30% { opacity:1; } }
.chat-input { display:flex;gap:10px;padding: 12px 20px;border-top:1px solid #eee; }
.chat-input .el-button { width:100px; }
</style>
