<template>
  <div>
    <h3 style="margin-bottom:16px;">⚙️ 个人设置</h3>

    <el-card style="margin-bottom:16px;">
      <template #header><strong>头像</strong></template>
      <div style="display:flex;align-items:center;gap:24px;">
        <div
          class="avatar-upload"
          @click="triggerUpload"
          @dragover.prevent="dragover = true"
          @dragleave.prevent="dragover = false"
          @drop.prevent="handleDrop"
          :class="{ 'drag-over': dragover }"
          title="点击选择或拖拽图片到此处"
        >
          <img v-if="avatarUrl" :src="avatarUrl" class="avatar-preview" />
          <div v-else class="avatar-placeholder">
            <span style="font-size:32px;">📷</span>
            <span style="font-size:12px;color:#999;">点击或拖拽</span>
          </div>
          <div class="avatar-overlay">
            <span>更换头像</span>
          </div>
        </div>
        <div>
          <p style="margin:0 0 8px;font-size:13px;color:#666;">点击或拖拽图片更换头像</p>
          <p style="margin:0;font-size:12px;color:#999;">支持 JPG、PNG、GIF、WebP，不超过 20MB</p>
          <el-button size="small" @click="triggerUpload" type="primary" style="margin-top:8px;">选择图片</el-button>
        </div>
      </div>
      <input ref="fileInput" type="file" accept="image/*" style="display:none" @change="handleFile" />
    </el-card>

    <!-- Crop dialog -->
    <el-dialog v-model="cropVisible" title="裁剪头像（拖拽调整位置，滑块缩放）" width="420px">
      <div ref="cropBox" class="crop-box" @mousedown="cropDrag=true" @mousemove="e => cropDrag && onCropDrag(e)" @mouseup="cropDrag=false" @mouseleave="cropDrag=false"
        @touchstart="cropDrag=true" @touchmove="e => cropDrag && onCropDrag(e.touches[0])" @touchend="cropDrag=false"
        @wheel.prevent="onCropWheel">
        <img :src="cropSrc" class="crop-img" :style="{transform:`translate(${cropX}px,${cropY}px) scale(${cropScale})`,width:'100%'}" draggable="false" />
        <div class="crop-mask"></div>
      </div>
      <div style="text-align:center;margin-top:12px;">
        <span style="font-size:12px;color:#999;">缩放</span>
        <el-slider v-model="cropScale" :min="0.5" :max="2.5" :step="0.05" style="width:180px;display:inline-block;margin:0 12px;" />
      </div>
      <template #footer>
        <el-button @click="cropVisible=false">取消</el-button>
        <el-button type="primary" @click="doCropAndUpload" :loading="avatarLoading">裁剪并上传</el-button>
      </template>
    </el-dialog>

    <el-card style="margin-bottom:16px;">
      <template #header><strong>外观设置</strong></template>
      <div style="display:flex;align-items:center;justify-content:space-between;">
        <span>深色模式</span>
        <el-switch v-model="darkMode" @change="toggleDark" />
      </div>
    </el-card>

    <el-card style="margin-bottom:16px;">
      <template #header><strong>修改手机号</strong></template>
      <el-form :inline="true">
        <el-form-item label="新手机号">
          <el-input v-model="phoneForm.newPhone" placeholder="输入新手机号" style="width:180px;" />
        </el-form-item>
        <el-form-item label="验证码">
          <div style="display:flex;gap:8px;align-items:center;">
            <el-input v-model="phoneForm.code" placeholder="6位验证码" maxlength="6" style="width:120px;" />
            <span class="captcha-display" style="cursor:default;">{{ phoneCode }}</span>
          </div>
        </el-form-item>
        <el-form-item>
          <el-button @click="sendPhoneCode" :loading="phoneSending" v-if="!phoneCodeSent">获取验证码</el-button>
          <el-button type="primary" @click="changePhone" :loading="phoneLoading" v-else>确认修改</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-bottom:16px;">
      <template #header><strong>修改昵称</strong></template>
      <el-form :inline="true">
        <el-form-item label="昵称">
          <el-input v-model="nickname" placeholder="输入新昵称" style="width:200px" maxlength="50" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="updateNickname" :loading="nickLoading">保存</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card>
      <template #header><strong>修改密码</strong></template>
      <el-form label-position="top" style="max-width:400px;">
        <el-form-item label="新密码">
          <el-input v-model="pwdForm.newPassword" type="password" show-password placeholder="6-20位，仅字母和数字" />
        </el-form-item>
        <el-form-item label="确认密码">
          <el-input v-model="pwdForm.confirmPassword" type="password" show-password placeholder="再次输入新密码" />
        </el-form-item>
        <el-form-item label="验证码">
          <div style="display:flex;gap:12px;align-items:center;">
            <el-input v-model="pwdForm.captcha" placeholder="4位验证码" maxlength="4" style="width:130px;" />
            <span class="captcha-display">{{ captchaCode }}</span>
          </div>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="changePassword" :loading="pwdLoading">修改密码</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card>
      <template #header><strong>账号管理</strong></template>
      <template v-if="store.isAdmin">
        <el-alert type="info" title="管理员账号无法注销" show-icon :closable="false" />
      </template>
      <template v-else>
        <p style="font-size:13px;color:#999;margin-bottom:12px;">注销后有 7 天冷静期，期间登录自动取消注销。到期后账号和手机号永久释放。</p>
        <el-button v-if="!deleteInfo" type="danger" @click="startDeleteFlow" :loading="delLoading">申请注销账号</el-button>
        <div v-else>
          <el-alert type="warning" :title="deleteInfo" show-icon :closable="false" style="margin-bottom:8px;" />
          <el-button type="primary" @click="cancelDelete" :loading="delLoading">取消注销</el-button>
        </div>
      </template>
    </el-card>

    <!-- Delete confirmation dialog -->
    <el-dialog v-model="deleteDialog" title="注销账号" width="420px">
      <template v-if="deleteStep === 1">
        <el-alert type="error" title="注销账号操作不可逆，请确认是否注销？" show-icon :closable="false" style="margin-bottom:16px;" />
        <div style="display:flex;gap:12px;justify-content:center;">
          <el-button @click="deleteDialog = false">否，我再想想</el-button>
          <el-button type="danger" @click="deleteStep = 2">是，继续注销</el-button>
        </div>
      </template>
      <template v-if="deleteStep === 2">
        <p style="margin-bottom:12px;">请输入手机号验证身份</p>
        <el-input v-model="deletePhone" placeholder="输入绑定的手机号" style="margin-bottom:12px;" />
        <div style="display:flex;gap:8px;align-items:center;margin-bottom:12px;">
          <el-input v-model="deleteCode" placeholder="6位验证码" maxlength="6" style="flex:1;" />
          <span class="captcha-display" style="cursor:default;">{{ deleteCodeDisplay }}</span>
        </div>
        <el-button @click="sendDeleteCode" :loading="deleteSending" style="width:100%;" v-if="!deleteCodeSent">获取验证码</el-button>
        <div style="display:flex;gap:12px;justify-content:center;margin-top:12px;">
          <el-button @click="deleteDialog = false; deleteStep = 1; deleteCodeSent = false;">取消</el-button>
          <el-button v-if="deleteCodeSent" type="danger" @click="confirmDelete" :loading="delLoading">确认注销</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import { profileApi } from "../api";
import { useUserStore } from "../stores/user";

const router = useRouter();
const store = useUserStore();

const nickname = ref("");
const nickLoading = ref(false);
const darkMode = ref(localStorage.getItem("darkMode") === "true");

function toggleDark(v: boolean) {
  localStorage.setItem("darkMode", String(v));
  document.body.classList.toggle("dark", v);
}
onMounted(() => { document.body.classList.toggle("dark", darkMode.value); });
const pwdLoading = ref(false);
const captchaCode = ref("----");
const dragover = ref(false);

const pwdForm = reactive({ newPassword: "", confirmPassword: "", captcha: "" });

// ── Phone Change ──────────────────────────────────────
const phoneForm = reactive({ newPhone: "", code: "" });
const phoneSending = ref(false);
const phoneLoading = ref(false);
const phoneCode = ref("------");
const phoneCodeSent = ref(false);

async function sendPhoneCode() {
  if (!/^1[3-9]\d{9}$/.test(phoneForm.newPhone)) { ElMessage.warning("请输入正确的手机号"); return; }
  phoneSending.value = true;
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch("/api/auth/change-phone/send-code", {
      method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ phone: phoneForm.newPhone }),
    });
    const data = await res.json();
    if (res.ok) {
      ElMessage.success("验证码已发送");
      phoneForm.code = data.code;
      phoneCode.value = data.code;
      phoneCodeSent.value = true;
    } else { ElMessage.error(data.detail || "发送失败"); }
  } catch (e: any) {
    console.error("[settings] send-phone-code error:", e);
    ElMessage.error(e.response?.data?.detail || "发送失败");
  }
  finally { phoneSending.value = false; }
}

async function changePhone() {
  if (!phoneForm.code) { ElMessage.warning("请输入验证码"); return; }
  phoneLoading.value = true;
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch("/api/auth/change-phone", {
      method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ phone: phoneForm.newPhone, code: phoneForm.code }),
    });
    const data = await res.json();
    if (res.ok) {
      ElMessage.success(data.message);
      phoneCodeSent.value = false;
      phoneForm.newPhone = ""; phoneForm.code = ""; phoneCode.value = "----";
    } else { ElMessage.error(data.detail || "修改失败"); }
  } catch (e: any) {
    console.error("[settings] change-phone error:", e);
    ElMessage.error("网络错误，修改失败");
  }
  finally { phoneLoading.value = false; }
}

// ── Avatar ──────────────────────────────────────────
const fileInput = ref<HTMLInputElement>();
const avatarFile = ref<File | null>(null);
const avatarUrl = ref("");
const avatarLoading = ref(false);

function triggerUpload() { fileInput.value?.click(); }

function handleFile(e: Event) {
  const files = (e.target as HTMLInputElement).files;
  if (files?.[0]) setFile(files[0]);
}

function handleDrop(e: DragEvent) {
  dragover.value = false;
  const files = e.dataTransfer?.files;
  if (files?.[0]) setFile(files[0]);
}

function setFile(file: File) {
  const valid = ["image/jpeg","image/png","image/gif","image/webp"];
  if (!valid.includes(file.type)) { ElMessage.warning("仅支持 JPG、PNG、GIF、WebP 格式"); return; }
  if (file.size > 20 * 1024 * 1024) { ElMessage.warning("图片大小不能超过 20MB"); return; }
  avatarFile.value = file;
  cropSrc.value = URL.createObjectURL(file);
  cropX.value = 0; cropY.value = 0; cropScale.value = 1;
  cropVisible.value = true;
}

// ── Crop ────────────────────────────────────────────
const cropVisible = ref(false);
const cropSrc = ref("");
const cropX = ref(0), cropY = ref(0), cropScale = ref(1);
const cropDrag = ref(false);
let cropStart = { x: 0, y: 0, cx: 0, cy: 0 };
function onCropDrag(e: MouseEvent | Touch) {
  if (!cropStart.x) { cropStart = { x: e.clientX, y: e.clientY, cx: cropX.value, cy: cropY.value }; return; }
  cropX.value = cropStart.cx + (e.clientX - cropStart.x);
  cropY.value = cropStart.cy + (e.clientY - cropStart.y);
}
function startDrag() { cropStart = { x: 0, y: 0, cx: 0, cy: 0 }; }

function onCropWheel(e: WheelEvent) {
  const delta = e.deltaY > 0 ? -0.05 : 0.05;
  cropScale.value = Math.max(0.5, Math.min(2.5, cropScale.value + delta));
}

async function doCropAndUpload() {
  if (!avatarFile.value) return;
  const size = 200;
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = size;
  const ctx = canvas.getContext('2d')!;

  // Draw circular clip
  ctx.beginPath(); ctx.arc(size/2, size/2, size/2, 0, Math.PI*2); ctx.clip();

  const img = new Image();
  img.src = cropSrc.value;
  await new Promise(r => { img.onload = r; });

  // Center the image, apply scale and offset
  const s = cropScale.value;
  const cx = cropX.value, cy = cropY.value;
  const iw = img.width, ih = img.height;
  const scale = (size / Math.min(iw, ih)) * s;
  const dx = (size - iw * scale) / 2 + cx;
  const dy = (size - ih * scale) / 2 + cy;

  ctx.drawImage(img, dx, dy, iw * scale, ih * scale);

  const blob = await new Promise<Blob>(r => canvas.toBlob(b => r(b!), 'image/jpeg', 0.9));
  const croppedFile = new File([blob], 'avatar.jpg', { type: 'image/jpeg' });

  avatarLoading.value = true;
  try {
    const fd = new FormData(); fd.append("file", croppedFile);
    const token = localStorage.getItem("token") || "";
    const res = await fetch("/api/auth/avatar", { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: fd });
    const data = await res.json();
    if (res.ok) {
      ElMessage.success("头像已更新");
      avatarUrl.value = data.avatar_url;
      if (store.user) store.user.avatar_url = data.avatar_url;
      localStorage.setItem("user", JSON.stringify(store.user));
      avatarFile.value = null; cropVisible.value = false;
    } else { ElMessage.error(data.detail || "上传失败"); }
  } catch (e: any) {
    console.error("[settings] avatar-upload error:", e);
    ElMessage.error("网络错误，上传失败");
  }
  finally { avatarLoading.value = false; }
}

// ── Password / Nickname ──────────────────────────────
onMounted(async () => {
  nickname.value = store.user?.nickname || "";
  avatarUrl.value = store.user?.avatar_url || "";
  await refreshCaptcha();
  // Check existing deletion status
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch("/api/auth/delete-account", { method: "POST", headers: { Authorization: `Bearer ${token}` } });
    const data = await res.json();
    if (data.message && data.message.includes("剩余")) deleteInfo.value = data.message;
  } catch {}
});

async function refreshCaptcha() {
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch(`/api/auth/profile/captcha`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    const code = res.headers.get("X-Captcha-Code") || "----";
    captchaCode.value = code;
    pwdForm.captcha = code;
  } catch (e: any) { console.error("[settings] refresh-captcha error:", e); captchaCode.value = "----"; }
}

async function updateNickname() {
  if (!nickname.value.trim()) { ElMessage.warning("请输入昵称"); return; }
  nickLoading.value = true;
  try {
    await profileApi.updateProfile(nickname.value.trim());
    if (store.user) store.user.nickname = nickname.value.trim();
    localStorage.setItem("user", JSON.stringify(store.user));
    ElMessage.success("昵称已更新");
  } catch (e: any) { ElMessage.error(e.response?.data?.detail || "更新失败"); }
  finally { nickLoading.value = false; }
}

async function changePassword() {
  if (!pwdForm.newPassword || !/^[A-Za-z0-9]{6,20}$/.test(pwdForm.newPassword)) { ElMessage.warning("新密码需6-20位，仅字母和数字"); return; }
  if (pwdForm.newPassword !== pwdForm.confirmPassword) { ElMessage.warning("两次输入的密码不一致"); return; }
  if (!pwdForm.captcha) { ElMessage.warning("请输入验证码"); return; }
  pwdLoading.value = true;
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch("/api/auth/password", { method: "PUT", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify({ new_password: pwdForm.newPassword, confirm_password: pwdForm.confirmPassword, captcha: pwdForm.captcha }) });
    const data = await res.json();
    if (res.ok) {
      ElMessage.success("密码修改成功，请重新登录");
      store.clearAuth();
      router.push("/login");
    } else {
      ElMessage.error(data.detail || "修改失败");
      refreshCaptcha();
    }
  } catch (e: any) {
    console.error("[settings] change-password error:", e);
    ElMessage.error("网络错误，修改失败");
    refreshCaptcha();
  }
  finally { pwdLoading.value = false; }
}

// ── Account Deletion ────────────────────────────────
const delLoading = ref(false);
const deleteInfo = ref("");
const deleteDialog = ref(false);
const deleteStep = ref(1);
const deletePhone = ref("");
const deleteCode = ref("");
const deleteCodeDisplay = ref("----");
const deleteCodeSent = ref(false);
const deleteSending = ref(false);

function startDeleteFlow() {
  if (store.isAdmin) { ElMessage.warning("管理员账号无法注销"); return; }
  deleteStep.value = 1;
  deletePhone.value = "";
  deleteCode.value = "";
  deleteCodeDisplay.value = "----";
  deleteCodeSent.value = false;
  deleteDialog.value = true;
}

async function sendDeleteCode() {
  if (!/^1(3[0-9]|4[5-9]|5[0-35-9]|6[56]|7[0-8]|8[0-9]|9[1-35-9])\d{8}$/.test(deletePhone.value)) {
    ElMessage.warning("请输入正确的手机号"); return;
  }
  deleteSending.value = true;
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch("/api/auth/change-phone/send-code", {
      method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ phone: deletePhone.value }),
    });
    const data = await res.json();
    if (res.ok) {
      deleteCode.value = data.code;
      deleteCodeDisplay.value = data.code;
      deleteCodeSent.value = true;
      ElMessage.success("验证码已发送");
    } else { ElMessage.error(data.detail || "发送失败"); }
  } catch (e: any) {
    console.error("[settings] send-delete-code error:", e);
    ElMessage.error("发送失败");
  }
  finally { deleteSending.value = false; }
}

async function confirmDelete() {
  if (!deleteCode.value) { ElMessage.warning("请输入验证码"); return; }
  delLoading.value = true;
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch("/api/auth/delete-account", { method: "POST", headers: { Authorization: `Bearer ${token}` } });
    const data = await res.json();
    if (res.ok) {
      deleteInfo.value = data.message;
      deleteDialog.value = false;
      ElMessage.success(data.message);
    } else { ElMessage.error(data.detail || "操作失败"); }
  } catch (e: any) {
    console.error("[settings] confirm-delete error:", e);
    ElMessage.error("网络错误，操作失败");
  }
  finally { delLoading.value = false; }
}

async function cancelDelete() {
  delLoading.value = true;
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch("/api/auth/cancel-delete", { method: "POST", headers: { Authorization: `Bearer ${token}` } });
    const data = await res.json();
    if (res.ok) { deleteInfo.value = ""; ElMessage.success(data.message); }
    else ElMessage.error(data.detail || "操作失败");
  } catch (e: any) { console.error("[settings] cancel-delete error:", e); ElMessage.error("网络错误"); }
  finally { delLoading.value = false; }
}

onMounted(async () => {
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch("/api/auth/delete-account", { method: "POST", headers: { Authorization: `Bearer ${token}` } });
    const data = await res.json();
    if (data.message && data.message.includes("剩余")) deleteInfo.value = data.message;
  } catch {}
});
</script>

<style scoped>
.avatar-upload {
  width: 100px; height: 100px; border-radius: 50%; overflow: hidden;
  border: 2px dashed #ddd; cursor: pointer; position: relative;
  flex-shrink: 0; transition: border-color .2s;
}
.avatar-upload.drag-over { border-color: #409eff; }
.avatar-upload:hover { border-color: #409eff; }
.avatar-preview { width: 100%; height: 100%; object-fit: cover; }
.avatar-placeholder { width: 100%; height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; }
.avatar-overlay {
  position: absolute; inset: 0; background: rgba(0,0,0,.4);
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 12px; opacity: 0; transition: opacity .2s;
}
.avatar-upload:hover .avatar-overlay { opacity: 1; }
.captcha-display {
  font-size: 22px; font-weight: bold; color: #667eea; letter-spacing: 4px;
  background: #f0f2ff; padding: 4px 12px; border-radius: 6px;
}
.crop-box { width:280px;height:280px;margin:0 auto;border-radius:50%;overflow:hidden;position:relative;cursor:move;background:#f0f0f0; }
.crop-img { position:absolute;top:0;left:0;pointer-events:none; }
.crop-mask { position:absolute;inset:0;border-radius:50%;box-shadow:0 0 0 999px rgba(0,0,0,.5);pointer-events:none; }
</style>
