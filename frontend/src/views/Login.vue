<template>
  <div class="auth-page">
    <el-card class="auth-card">
      <h2 style="text-align:center;margin-bottom:16px;color:#667eea;">🌍 登录</h2>

      <el-tabs v-model="loginMode" style="margin-bottom:8px;">
        <el-tab-pane label="用户名登录" name="user" />
        <el-tab-pane label="手机号登录" name="phone" />
      </el-tabs>

      <!-- Username login -->
      <el-form v-if="loginMode === 'user'" :model="form" :rules="rules" ref="formRef" label-position="top">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" show-password />
        </el-form-item>
        <el-form-item label="验证码" prop="captcha">
          <div style="display:flex;gap:12px;">
            <el-input v-model="form.captcha" placeholder="4位验证码" maxlength="4" />
            <img :src="captchaSrc" @click="refreshCaptcha" style="height:40px;cursor:pointer;border-radius:6px;" title="点击刷新" />
          </div>
        </el-form-item>
        <el-button type="primary" @click="handleLogin" style="width:100%;" :loading="loading">登 录</el-button>
        <p style="text-align:right;margin-top:8px;">
          <el-button text size="small" type="primary" @click="showForgot = true">忘记密码</el-button>
        </p>
      </el-form>

      <!-- Phone login -->
      <el-form v-if="loginMode === 'phone'" label-position="top">
        <el-form-item label="手机号">
          <el-input v-model="phoneLogin.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="验证码">
          <div style="display:flex;gap:12px;">
            <el-input v-model="phoneLogin.code" placeholder="6位短信验证码" maxlength="6" />
            <el-button :disabled="phoneCountdown > 0" @click="sendPhoneCode" style="width:130px;flex-shrink:0;">
              {{ phoneCountdown > 0 ? phoneCountdown + 's' : '获取验证码' }}
            </el-button>
          </div>
        </el-form-item>
        <el-button type="primary" @click="handlePhoneLogin" style="width:100%;" :loading="phoneLoading">登 录</el-button>
      </el-form>

      <p style="text-align:center;margin-top:16px;font-size:13px;color:#999;">
        还没有账号？<router-link to="/register">立即注册</router-link>
      </p>
    </el-card>

    <!-- Forgot password dialog -->
    <el-dialog v-model="showForgot" title="重置密码" width="420px">
      <el-form label-position="top">
        <el-form-item label="用户名">
          <el-input v-model="forgot.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="forgot.phone" placeholder="绑定的手机号" />
        </el-form-item>
        <el-form-item label="验证码">
          <div style="display:flex;gap:12px;align-items:center;">
            <el-input v-model="forgot.code" placeholder="6位验证码" maxlength="6" style="flex:1;" />
            <span class="captcha-display" style="cursor:default;">{{ forgotShowCode }}</span>
          </div>
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="forgot.newPwd" type="password" show-password placeholder="6-20位，仅字母和数字" />
        </el-form-item>
        <el-form-item label="确认密码">
          <el-input v-model="forgot.confirmPwd" type="password" show-password placeholder="再次输入新密码" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showForgot = false">取消</el-button>
        <el-button type="primary" @click="sendForgotCode" :loading="forgotSending" v-if="!forgot.codeSent">发送验证码</el-button>
        <el-button type="primary" @click="resetPassword" :loading="forgotLoading" v-else>重置密码</el-button>
      </template>
    </el-dialog>

  </div>
</template>

<script setup lang="ts">
import { ref, reactive, watch } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import { authApi } from "../api";
import { useUserStore } from "../stores/user";

const router = useRouter();
const store = useUserStore();

const loginMode = ref("user");
const loading = ref(false);
const formRef = ref();
const form = reactive({ username: "", password: "", captcha: "" });
const rules = {
  username: [{ required: true, message: "请输入用户名", trigger: "blur" }],
  password: [{ required: true, message: "请输入密码", trigger: "blur" }],
  captcha: [{ required: true, pattern: /^[a-zA-Z0-9]{4}$/, message: "4位字母或数字", trigger: "blur" }],
};

const captchaSrc = ref(authApi.captchaUrl("init"));
function refreshCaptcha() {
  captchaSrc.value = authApi.captchaUrl(form.username || "init") + "&t=" + Date.now();
}

async function handleLogin() {
  const valid = await formRef.value?.validate().catch(() => false);
  if (!valid) return;
  loading.value = true;
  try {
    const { data } = await authApi.login(form);
    store.setAuth(data.access_token, data.user);
    ElMessage.success("登录成功");
    router.push("/home");
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || "登录失败");
    refreshCaptcha();
  } finally { loading.value = false; }
}

// Phone login
const phoneLogin = reactive({ phone: "", code: "" });
const phoneLoading = ref(false);
const phoneCountdown = ref(0);
async function sendPhoneCode() {
  if (!/^1[3-9]\d{9}$/.test(phoneLogin.phone)) { ElMessage.warning("请输入正确的手机号"); return; }
  try {
    const { data } = await authApi.sendSms(phoneLogin.phone);
    ElMessage.success("验证码已发送");
    phoneLogin.code = data.code;
    phoneCountdown.value = 60;
    const t = setInterval(() => { phoneCountdown.value--; if (phoneCountdown.value <= 0) clearInterval(t); }, 1000);
  } catch (e: any) {
    console.error("[phone-login] send-sms error:", e);
    ElMessage.error(e.response?.data?.detail || "发送失败");
  }
}

async function handlePhoneLogin() {
  if (!phoneLogin.phone) { ElMessage.warning("请输入手机号"); return; }
  if (!phoneLogin.code) { ElMessage.warning("请输入验证码"); return; }
  phoneLoading.value = true;
  try {
    const { data } = await authApi.loginByPhone(phoneLogin.phone, phoneLogin.code);
    store.setAuth(data.access_token, data.user);
    ElMessage.success("登录成功");
    router.push("/home");
  } catch (e: any) {
    console.error("[phone-login] error:", e);
    ElMessage.error(e.response?.data?.detail || "登录失败");
  }
  finally { phoneLoading.value = false; }
}

// Forgot password
const showForgot = ref(false);
const forgot = reactive({ username: "", phone: "", code: "", newPwd: "", confirmPwd: "", codeSent: false });
const forgotSending = ref(false);
const forgotLoading = ref(false);
const forgotShowCode = ref("");

function resetForgotState() {
  forgot.username = "";
  forgot.phone = "";
  forgot.code = "";
  forgot.newPwd = "";
  forgot.confirmPwd = "";
  forgot.codeSent = false;
  forgotShowCode.value = "";
}

watch(showForgot, (val) => {
  if (val) resetForgotState();
});

async function sendForgotCode() {
  if (!forgot.username) { ElMessage.warning("请输入用户名"); return; }
  if (!forgot.phone) { ElMessage.warning("请输入手机号"); return; }
  if (!/^1[3-9]\d{9}$/.test(forgot.phone)) { ElMessage.warning("请输入正确的11位手机号"); return; }
  forgotSending.value = true;
  try {
    const { data } = await authApi.forgotSendCode(forgot.username, forgot.phone);
    ElMessage.success("验证码已发送");
    forgot.code = data.code;
    forgotShowCode.value = data.code;
    forgot.codeSent = true;
  } catch (e: any) {
    console.error("[forgot-password] send-code error:", e);
    ElMessage.error(e.response?.data?.detail || "发送失败");
  } finally { forgotSending.value = false; }
}

async function resetPassword() {
  if (!forgot.code) { ElMessage.warning("请输入验证码"); return; }
  if (!forgot.newPwd || !/^[A-Za-z0-9]{6,20}$/.test(forgot.newPwd)) {
    ElMessage.warning("新密码需6-20位，仅字母和数字"); return;
  }
  if (forgot.newPwd !== forgot.confirmPwd) {
    ElMessage.warning("两次输入的密码不一致"); return;
  }
  forgotLoading.value = true;
  try {
    await authApi.forgotReset(forgot.username, forgot.phone, forgot.code, forgot.newPwd);
    ElMessage.success("密码重置成功，请重新登录");
    showForgot.value = false;
    resetForgotState();
  } catch (e: any) {
    console.error("[forgot-password] reset error:", e);
    ElMessage.error(e.response?.data?.detail || "重置失败");
  } finally { forgotLoading.value = false; }
}
</script>

<style scoped>
.auth-page {
  height: 100vh; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
  position: relative; overflow: hidden;
}
.auth-page::before {
  content: ""; position: absolute; inset: 0;
  background: radial-gradient(circle at 20% 80%, rgba(120,119,198,0.3) 0%, transparent 50%),
              radial-gradient(circle at 80% 20%, rgba(255,255,255,0.08) 0%, transparent 50%),
              radial-gradient(circle at 50% 50%, rgba(100,180,255,0.15) 0%, transparent 70%);
  animation: authGlow 8s ease-in-out infinite alternate;
}
@keyframes authGlow {
  0% { opacity: 0.7; }
  100% { opacity: 1; }
}
.auth-card {
  width: 420px; max-width: 92vw; z-index: 1;
  backdrop-filter: blur(20px); background: rgba(255,255,255,0.92) !important;
  border: 1px solid rgba(255,255,255,0.3) !important;
  box-shadow: 0 20px 60px rgba(0,0,0,0.3), 0 0 80px rgba(100,100,255,0.1) !important;
  animation: cardIn 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}
@keyframes cardIn {
  from { opacity: 0; transform: translateY(30px) scale(0.96); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}
.captcha-display { font-size: 20px; font-weight: bold; color: #667eea; letter-spacing: 4px; background: #f0f2ff; padding: 4px 12px; border-radius: 6px; }
</style>
