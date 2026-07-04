<template>
  <div>
    <h3 style="margin-bottom:16px;">📚 智能知识库（RAG）</h3>
    <el-card style="margin-bottom:16px;">
      <div style="display:flex;gap:12px;align-items:center;">
        <el-upload :show-file-list="false" :before-upload="uploadDoc" accept=".pdf,.txt,.doc,.docx">
          <el-button type="primary">📄 上传文档</el-button>
        </el-upload>
        <span style="font-size:12px;color:#999;">支持 PDF / TXT / DOC / DOCX，AI 基于文档内容回答</span>
      </div>
      <div style="margin-top:12px;" v-if="docs.length > 0">
        <el-tag v-for="d in docs" :key="d.id" closable @close="delDoc(d.id)" style="margin:4px;">{{ d.filename }}</el-tag>
      </div>
    </el-card>

    <el-card>
      <div style="display:flex;gap:12px;">
        <el-input v-model="question" placeholder="基于知识库提问…" style="flex:1;" @keyup.enter="ask" />
        <el-button type="primary" @click="ask" :loading="l">提问</el-button>
      </div>
      <div v-if="answer" v-html="marked.parse(answer)" style="margin-top:16px;padding:16px;background:#fafbfc;border-radius:8px;line-height:1.8;"></div>
      <el-empty v-if="!answer && !l" description="上传旅游文档后，可以向 AI 提问获取精准答案" />
    </el-card>
  </div>
</template>
<script setup lang="ts">
import { ref, onMounted } from "vue"; import { aiApi } from "../api"; import { marked } from "marked"; import { ElMessage } from "element-plus";
const docs = ref<any[]>([]), question = ref(""), answer = ref(""), l = ref(false);
async function loadDocs() { try { docs.value = (await aiApi.knowledgeList()).data; } catch {} }
async function uploadDoc(file: File) { try { await aiApi.uploadKnowledge(file); ElMessage.success("上传成功"); loadDocs(); } catch { ElMessage.error("上传失败"); } return false; }
async function delDoc(id: number) { await aiApi.deleteKnowledge(id); ElMessage.success("已删除"); loadDocs(); }
async function ask() { if (!question.value.trim()) { ElMessage.warning("请输入问题"); return; } l.value = true; try { answer.value = (await aiApi.queryKnowledge(question.value)).data.answer; } catch { answer.value = "查询失败"; } finally { l.value = false; } }
onMounted(loadDocs);
</script>
