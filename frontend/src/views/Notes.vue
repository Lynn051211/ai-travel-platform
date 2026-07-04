<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px;">
      <h3>📝 游记分享</h3>
      <div style="display:flex;gap:8px;align-items:center;">
        <el-input v-model="searchKeyword" placeholder="搜索游记..." size="small" style="width:180px;" clearable @input="onSearch" />
        <el-radio-group v-model="noteTab" size="small" @change="loadNotes">
          <el-radio-button value="published">已发布</el-radio-button>
          <el-radio-button value="drafts">我的草稿</el-radio-button>
        </el-radio-group>
        <el-button type="primary" @click="openCreate">发布游记</el-button>
      </div>
    </div>

    <!-- ═══ Create / Edit Dialog ═══ -->
    <el-dialog v-model="showForm" :title="editingId ? '编辑游记' : '发布游记'" width="650px">
      <el-form :model="form">
        <el-form-item label="标题"><el-input v-model="form.title" placeholder="游记标题" /></el-form-item>
        <el-form-item label="城市"><el-input v-model="form.city" placeholder="目的地城市" /></el-form-item>
        <el-form-item label="评分">
          <el-rate v-model="form.rating" :max="5" show-score text-color="#ff9900" />
        </el-form-item>
        <el-form-item label="内容">
          <div style="position:relative;">
            <el-input v-model="form.content" type="textarea" :rows="6" placeholder="分享你的旅行故事…" />
            <el-button size="small" @click="noteEmojiOpen = !noteEmojiOpen; noteEmojiTrigger = $event.target" style="position:absolute;right:8px;bottom:8px;">😊</el-button>
            <EmojiPicker v-if="noteEmojiOpen" :triggerEl="noteEmojiTrigger" @pick="e => { form.content += e; noteEmojiOpen = false; }" @sticker="u => { previewUrls.push(u); form.image_urls = JSON.stringify(previewUrls); noteEmojiOpen = false; }" @close="noteEmojiOpen = false" />
          </div>
        </el-form-item>
        <el-form-item label="照片（JPG/PNG/GIF/WebP）">
          <div class="upload-preview-row" v-if="previewUrls.length">
            <div v-for="(url, i) in previewUrls" :key="'p'+i" class="upload-thumb">
              <img :src="url" />
              <span class="upload-del" @click="removePreview(i)">✕</span>
            </div>
          </div>
          <el-upload :show-file-list="false" :before-upload="(f:any) => handleFileUpload(f, 'image')" accept="image/*" multiple style="display:inline-block;">
            <el-button size="small">📷 选择照片</el-button>
          </el-upload>
          <span style="font-size:12px;color:#999;margin-left:8px;">{{ parseImages(form.image_urls).length }} 张</span>
        </el-form-item>
        <el-form-item label="视频（MP4/MOV/AVI/WebM）">
          <div class="upload-preview-row" v-if="videoPreviews.length">
            <div v-for="(url, i) in videoPreviews" :key="'v'+i" class="upload-thumb video">
              <video :src="url" />
              <span class="upload-del" @click="removeVideoPreview(i)">✕</span>
            </div>
          </div>
          <el-upload :show-file-list="false" :before-upload="(f:any) => handleFileUpload(f, 'video')" accept="video/*" multiple style="display:inline-block;">
            <el-button size="small">🎬 选择视频</el-button>
          </el-upload>
          <span style="font-size:12px;color:#999;margin-left:8px;">{{ parseImages(form.video_urls).length }} 个</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showForm = false">取消</el-button>
        <el-button @click="saveDraft" v-if="!editingId">存草稿</el-button>
        <el-button type="primary" @click="publish">{{ editingId ? '保存修改' : '发布' }}</el-button>
      </template>
    </el-dialog>

    <!-- ═══ Notes List ═══ -->
    <el-card v-for="n in notes" :key="n.id" style="margin-bottom:12px;">
      <div style="display:flex;justify-content:space-between;">
        <h4>{{ n.title }} <el-tag size="small" v-if="n.city">{{ n.city }}</el-tag> <el-tag size="small" type="info" v-if="n.status==='draft'">草稿</el-tag></h4>
        <span style="font-size:12px;color:#999;display:flex;align-items:center;gap:6px;">
          <img v-if="n.avatar_url" :src="n.avatar_url" style="width:20px;height:20px;border-radius:50%;object-fit:cover;" />
          {{ n.username }} · {{ n.created_at?.slice(0,10) }}
        </span>
      </div>
      <el-rate v-if="n.rating" v-model="n.rating" disabled show-score text-color="#ff9900" size="small" style="margin-bottom:4px;" />
      <p style="margin:8px 0;white-space:pre-wrap;">{{ n.content?.slice(0, 300) }}{{ n.content?.length > 300 ? '...' : '' }}</p>
      <ImageGallery v-if="parseImages(n.image_urls).length" :images="n.image_urls" />
      <div v-if="parseImages(n.video_urls).length" style="display:flex;flex-wrap:wrap;gap:8px;margin:8px 0;">
        <div v-for="(vu, i) in parseImages(n.video_urls)" :key="'nv'+i" style="width:200px;">
          <video :src="vu" controls style="width:100%;max-height:150px;border-radius:8px;" />
        </div>
      </div>
      <div style="display:flex;gap:12px;">
        <el-button text @click="toggleLike(n)">{{ n.is_liked ? '❤️' : '🤍' }} {{ n.likes_count }}</el-button>
        <el-button text @click="toggleFav('note', n)">{{ n.is_favorited ? '★' : '☆' }} 收藏</el-button>
        <el-button text @click="shareNote(n)">🔗 分享</el-button>
        <el-button text @click="exportNote(n)">📥 导出</el-button>
        <el-button text @click="openComments(n)">💬 评论</el-button>
        <el-button text type="warning" v-if="n.user_id === user?.id" @click="openEdit(n)">编辑</el-button>
        <el-button text type="danger" v-if="n.user_id === user?.id || user?.role === 'admin'" @click="delNote(n.id)">删除</el-button>
      </div>

      <!-- ═══ Comments ═══ -->
      <div v-if="commentNote === n.id" style="margin-top:12px;padding-top:12px;border-top:1px solid #eee;">
        <div v-for="c in comments" :key="c.id" style="padding:6px 0;font-size:13px;" :style="{ marginLeft: c.parent_id ? '28px' : '0' }">
          <img v-if="c.avatar_url" :src="c.avatar_url" style="width:18px;height:18px;border-radius:50%;object-fit:cover;vertical-align:middle;margin-right:4px;" />
          <b>{{ c.username }}</b>
          <span v-if="c.reply_to_username" style="color:#1a56db;font-size:12px;"> @{{ c.reply_to_username }}</span>
          : {{ c.content }}
          <span style="color:#999;font-size:11px;float:right;">{{ c.created_at?.slice(0,10) }}</span>
          <div style="margin-top:2px;">
            <el-button text size="small" @click="startReply(c, n.id)">回复</el-button>
          </div>
          <div v-if="parseImages(c.image_urls).length" style="display:flex;flex-wrap:wrap;gap:6px;margin-top:4px;">
            <img v-for="(img, i) in parseImages(c.image_urls)" :key="i" :src="img" style="width:80px;height:80px;object-fit:cover;border-radius:8px;cursor:pointer;" @click="previewImg = img" />
          </div>
        </div>
        <!-- Reply indicator -->
        <div v-if="replyTo" style="font-size:12px;color:#1a56db;margin-bottom:6px;">
          回复 @{{ replyTo.username }}: <el-button text size="small" @click="replyTo=null">取消</el-button>
        </div>
        <!-- Comment input -->
        <div v-if="commentPreviews.length" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:6px;">
          <div v-for="(url, i) in commentPreviews" :key="'cp'+i" style="position:relative;width:60px;height:60px;">
            <img :src="url" style="width:100%;height:100%;object-fit:cover;border-radius:6px;" />
            <span @click="removeCommentPreview(i)" style="position:absolute;top:-4px;right:-4px;width:16px;height:16px;background:rgba(255,0,0,.8);color:#fff;border-radius:50%;font-size:10px;display:flex;align-items:center;justify-content:center;cursor:pointer;">✕</span>
          </div>
        </div>
        <div style="display:flex;gap:6px;margin-top:8px;align-items:center;">
          <el-input v-model="commentText" placeholder="写评论…" size="small" style="flex:1;" @keyup.enter="addComment(n.id)" />
          <div style="position:relative;overflow:visible;">
            <el-button size="small" @click="commentEmojiOpen = !commentEmojiOpen; commentEmojiTrigger = $event.target">😊</el-button>
            <EmojiPicker v-if="commentEmojiOpen" :triggerEl="commentEmojiTrigger" @pick="e => { commentText += e; commentEmojiOpen = false; }" @sticker="u => { commentPreviews.push(u); commentEmojiOpen = false; }" @close="commentEmojiOpen = false" />
          </div>
          <el-upload :show-file-list="false" :before-upload="(f:any) => handleCommentImage(f)" accept="image/*" style="display:inline-block;">
            <el-button size="small">📷</el-button>
          </el-upload>
          <el-button size="small" type="primary" @click="addComment(n.id)">发送</el-button>
        </div>
      </div>
    </el-card>
    <el-empty v-if="notes.length === 0" :description="noteTab==='drafts' ? '暂无草稿' : '还没有游记，来写第一篇吧'" />

    <!-- Pagination -->
    <div style="display:flex;justify-content:center;margin-top:16px;" v-if="total > pageSize">
      <el-pagination v-model:current-page="page" :page-size="pageSize" :total="total" layout="prev, pager, next" @current-change="loadNotes" />
    </div>

    <!-- Image preview overlay -->
    <div v-if="previewImg" @click="previewImg = ''" style="position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.85);display:flex;align-items:center;justify-content:center;cursor:pointer;">
      <img :src="previewImg" style="max-width:90vw;max-height:90vh;border-radius:8px;" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from "vue";
import { contentApi } from "../api";
import { ElMessage, ElMessageBox } from "element-plus";
import { useUserStore } from "../stores/user";
import EmojiPicker from "../components/EmojiPicker.vue";
import ImageGallery from "../components/ImageGallery.vue";

const store = useUserStore();
const user = store.user;
const notes = ref<any[]>([]);
const showForm = ref(false);
const editingId = ref(0);
const noteEmojiOpen = ref(false);
const commentEmojiOpen = ref(false);
const noteEmojiTrigger = ref<HTMLElement | null>(null);
const commentEmojiTrigger = ref<HTMLElement | null>(null);
const previewImg = ref("");
const form = reactive<Record<string, any>>({ title: "", city: "", content: "", image_urls: "[]", video_urls: "[]", rating: 0, status: "published" });
const commentNote = ref(0);
const comments = ref<any[]>([]);
const commentText = ref("");
const commentPreviews = ref<string[]>([]);
const previewUrls = ref<string[]>([]);
const videoPreviews = ref<string[]>([]);
const replyTo = ref<any>(null);

// Pagination & search
const noteTab = ref("published");
const page = ref(1);
const pageSize = ref(10);
const total = ref(0);
const searchKeyword = ref("");
let searchTimer: any = null;

function parseImages(raw: string): string[] {
  try { return JSON.parse(raw || "[]"); } catch { return []; }
}

function removePreview(i: number) {
  previewUrls.value.splice(i, 1);
  form.image_urls = JSON.stringify(previewUrls.value);
}
function removeVideoPreview(i: number) {
  videoPreviews.value.splice(i, 1);
  form.video_urls = JSON.stringify(videoPreviews.value);
}

async function handleFileUpload(file: File, type: string) {
  const imgTypes = ["image/jpeg","image/jpg","image/png","image/gif","image/webp"];
  const vidTypes = ["video/mp4","video/quicktime","video/x-msvideo","video/webm"];
  if (type === 'image') {
    if (!imgTypes.includes(file.type)) { ElMessage.warning("仅支持 JPG、JPEG、PNG、GIF、WebP 格式"); return; }
  } else {
    if (!vidTypes.includes(file.type)) { ElMessage.warning("仅支持 MP4、MOV、AVI、WebM 格式"); return; }
  }
  if (file.size > 50 * 1024 * 1024) { ElMessage.warning("文件大小不能超过 50MB"); return; }

  const fd = new FormData(); fd.append("file", file);
  const token = localStorage.getItem("token") || "";
  try {
    const res = await fetch("/api/upload", { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: fd });
    const data = await res.json();
    if (res.ok) {
      if (type === 'image') {
        previewUrls.value.push(data.url);
        form.image_urls = JSON.stringify(previewUrls.value);
      } else {
        videoPreviews.value.push(data.url);
        form.video_urls = JSON.stringify(videoPreviews.value);
      }
      ElMessage.success("上传成功");
    } else { ElMessage.error(data.detail || "上传失败"); }
  } catch { ElMessage.error("上传失败"); }
}

function resetForm() {
  form.title = form.city = form.content = ""; form.image_urls = "[]"; form.video_urls = "[]"; form.rating = 0; form.status = "published";
  previewUrls.value = []; videoPreviews.value = [];
  editingId.value = 0;
}

function openCreate() {
  resetForm();
  showForm.value = true;
}

function openEdit(note: any) {
  editingId.value = note.id;
  form.title = note.title; form.city = note.city || ""; form.content = note.content;
  form.image_urls = note.image_urls || "[]"; form.video_urls = note.video_urls || "[]";
  form.rating = note.rating || 0; form.status = note.status || "published";
  previewUrls.value = parseImages(note.image_urls);
  videoPreviews.value = parseImages(note.video_urls);
  showForm.value = true;
}

async function publish() {
  if (!form.title.trim()) { ElMessage.warning("请输入游记标题"); return; }
  if (!form.content.trim()) { ElMessage.warning("请输入游记内容"); return; }
  try {
    form.image_urls = JSON.stringify(previewUrls.value);
    form.video_urls = JSON.stringify(videoPreviews.value);
    form.status = "published";
    if (editingId.value) {
      await contentApi.updateNote(editingId.value, { ...form });
      ElMessage.success("修改成功");
    } else {
      await contentApi.createNote({ ...form });
      ElMessage.success("发布成功");
    }
    showForm.value = false;
    resetForm();
    loadNotes();
  } catch (e: any) { ElMessage.error(e.response?.data?.detail || "操作失败"); }
}

async function saveDraft() {
  if (!form.title.trim()) { ElMessage.warning("请输入游记标题"); return; }
  try {
    form.image_urls = JSON.stringify(previewUrls.value);
    form.video_urls = JSON.stringify(videoPreviews.value);
    form.status = "draft";
    await contentApi.createNote({ ...form });
    ElMessage.success("草稿已保存");
    showForm.value = false;
    resetForm();
    loadNotes();
  } catch (e: any) { ElMessage.error(e.response?.data?.detail || "保存失败"); }
}

async function loadNotes() {
  try {
    const params: Record<string, any> = { page: page.value, page_size: pageSize.value };
    if (noteTab.value === "drafts") {
      params.my = "drafts";
    }
    if (searchKeyword.value.trim()) {
      params.keyword = searchKeyword.value.trim();
    }
    const { data } = await contentApi.notes(params);
    notes.value = data.items || data; // compat: if api returns array directly
    total.value = data.total || 0;
  } catch { ElMessage.error("加载游记失败"); }
}

function onSearch() {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => { page.value = 1; loadNotes(); }, 300);
}

async function toggleLike(note: any) {
  try {
    const { data } = await contentApi.toggleLike(note.id);
    note.likes_count = data.likes_count;
    note.is_liked = data.liked;
  } catch { ElMessage.error("操作失败"); }
}

async function toggleFav(type: string, note: any) {
  try {
    const { data } = await contentApi.toggleFavorite(type, note.id);
    note.is_favorited = data.favorited;
    ElMessage.success(data.favorited ? "已收藏" : "已取消");
  } catch { ElMessage.error("操作失败"); }
}

async function openComments(note: any) {
  commentNote.value = note.id;
  replyTo.value = null;
  try { comments.value = (await contentApi.comments(note.id)).data; } catch { ElMessage.error("加载评论失败"); }
}

function startReply(comment: any, _noteId: number) {
  replyTo.value = comment;
  commentText.value = "";
  commentPreviews.value = [];
}

async function handleCommentImage(file: File) {
  const imgTypes = ["image/jpeg","image/jpg","image/png","image/gif","image/webp"];
  if (!imgTypes.includes(file.type)) { ElMessage.warning("仅支持 JPG、PNG、GIF、WebP 格式"); return; }
  if (file.size > 20 * 1024 * 1024) { ElMessage.warning("图片大小不能超过 20MB"); return; }
  const fd = new FormData(); fd.append("file", file);
  const token = localStorage.getItem("token") || "";
  try {
    const res = await fetch("/api/upload", { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: fd });
    const data = await res.json();
    if (res.ok) {
      commentPreviews.value.push(data.url);
      ElMessage.success("图片已添加");
    } else { ElMessage.error(data.detail || "上传失败"); }
  } catch { ElMessage.error("上传失败"); }
}

function removeCommentPreview(i: number) { commentPreviews.value.splice(i, 1); }

async function addComment(noteId: number) {
  if (!commentText.value.trim() && commentPreviews.value.length === 0) { ElMessage.warning("请输入评论内容或添加图片"); return; }
  try {
    const imgUrls = JSON.stringify(commentPreviews.value);
    const parentId = replyTo.value?.id || undefined;
    const replyToUserId = replyTo.value?.user_id || undefined;
    await contentApi.addComment(noteId, commentText.value || "", imgUrls, parentId, replyToUserId);
    commentText.value = "";
    commentPreviews.value = [];
    replyTo.value = null;
    openComments({ id: noteId });
  } catch (e: any) { ElMessage.error(e.response?.data?.detail || "评论失败"); }
}

function exportNote(note: any) {
  const text = `标题：${note.title}\n作者：${note.username}\n日期：${note.created_at?.slice(0,10)}\n城市：${note.city || '未指定'}\n评分：${'⭐'.repeat(note.rating||0)}\n\n${note.content}\n\n—— 来自云游`;
  const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
  a.download = `${note.title}.txt`; a.click();
  ElMessage.success("导出成功");
}

async function shareNote(note: any) {
  const url = `${window.location.origin}/#/notes`;
  try { await navigator.clipboard.writeText(url); ElMessage.success("链接已复制，分享给好友吧"); }
  catch { ElMessage.info(`分享链接：${url}`); }
}

async function delNote(id: number) {
  try { await ElMessageBox.confirm("确定删除这篇游记吗？", "确认", { type: "warning" }); } catch { return; }
  try {
    await contentApi.deleteNote(id);
    ElMessage.success("已删除");
    loadNotes();
  } catch (e: any) { ElMessage.error(e.response?.data?.detail || "删除失败"); }
}

onMounted(loadNotes);
</script>

<style scoped>
.upload-preview-row { display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px; }
.upload-thumb { position:relative;width:72px;height:72px;border-radius:8px;overflow:hidden;border:1px solid #e0e0e0; }
.upload-thumb img,.upload-thumb video { width:100%;height:100%;object-fit:cover; }
.upload-del { position:absolute;top:2px;right:2px;width:18px;height:18px;background:rgba(255,0,0,.8);color:#fff;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:11px;cursor:pointer;opacity:0;transition:opacity .15s; }
.upload-thumb:hover .upload-del { opacity:1; }
</style>
