<template>
  <div class="auth-page">
    <el-card class="auth-card">
      <h2 style="text-align:center;margin-bottom:24px;color:#667eea;">📝 注册账号</h2>
      <el-form :model="form" :rules="rules" ref="formRef" label-position="top">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="6-20位，汉字/字母/数字" maxlength="20" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" placeholder="11位中国大陆手机号" maxlength="11" />
        </el-form-item>
        <el-form-item label="短信验证码" prop="smsCode">
          <div style="display:flex;gap:12px;">
            <el-input v-model="form.smsCode" placeholder="6位数字" maxlength="6" />
            <el-button @click="sendSms" :disabled="smsCountdown > 0" style="white-space:nowrap;">
              {{ smsCountdown > 0 ? `${smsCountdown}s` : "获取验证码" }}
            </el-button>
          </div>
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" placeholder="8-16位，含字母和数字" show-password />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input v-model="form.confirmPassword" type="password" placeholder="再次输入密码" show-password />
        </el-form-item>
        <el-button type="primary" @click="handleRegister" style="width:100%;" :loading="loading">注 册</el-button>
      </el-form>
      <p style="text-align:center;margin-top:16px;font-size:13px;color:#999;">
        已有账号？<router-link to="/login">立即登录</router-link>
      </p>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import { authApi } from "../api";

const router = useRouter();
const formRef = ref();
const loading = ref(false);
const smsCountdown = ref(0);
const form = reactive({
  username: "", phone: "", smsCode: "", password: "", confirmPassword: "",
});

const validateUsername = (_: any, value: string, cb: any) => {
  if (!/^[a-zA-Z0-9一-龥]{6,20}$/.test(value)) cb(new Error("6-20位汉字/字母/数字"));
  else cb();
};
const validatePhone = (_: any, value: string, cb: any) => {
  if (!/^1[3-9]\d{9}$/.test(value)) cb(new Error("请输入正确的手机号"));
  else cb();
};
const validateSms = (_: any, value: string, cb: any) => {
  if (!/^\d{6}$/.test(value)) cb(new Error("6位数字验证码"));
  else cb();
};
const validatePassword = (_: any, value: string, cb: any) => {
  if (!/^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{8,16}$/.test(value)) cb(new Error("8-16位，需包含字母和数字"));
  else cb();
};
const validateConfirm = (_: any, value: string, cb: any) => {
  if (value !== form.password) cb(new Error("两次密码不一致"));
  else cb();
};

const rules = {
  username: [{ required: true, validator: validateUsername, trigger: "blur" }],
  phone: [{ required: true, validator: validatePhone, trigger: "blur" }],
  smsCode: [{ required: true, validator: validateSms, trigger: "blur" }],
  password: [{ required: true, validator: validatePassword, trigger: "blur" }],
  confirmPassword: [{ required: true, validator: validateConfirm, trigger: "blur" }],
};

async function sendSms() {
  if (!/^1[3-9]\d{9}$/.test(form.phone)) {
    ElMessage.warning("请先输入正确的手机号");
    return;
  }
  try {
    const { data } = await authApi.sendSms(form.phone);
    form.smsCode = data.code;  // auto-fill
    ElMessage.success(`验证码已发送（开发模式：${data.code}），有效期5分钟`);
    smsCountdown.value = 60;
    const timer = setInterval(() => { smsCountdown.value--; if (smsCountdown.value <= 0) clearInterval(timer); }, 1000);
  } catch {
    ElMessage.error("发送失败");
  }
}

async function handleRegister() {
  const valid = await formRef.value?.validate().catch(() => false);
  if (!valid) return;
  loading.value = true;
  try {
    await authApi.register(form);
    ElMessage.success("注册成功，请登录");
    router.push("/login");
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || "注册失败");
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.auth-page { height: 100vh; display: flex; align-items: center; justify-content: center; background: linear-gradient(135deg, #667eea20, #764ba220); }
.auth-card { width: 460px; max-width: 94vw; }
</style>
