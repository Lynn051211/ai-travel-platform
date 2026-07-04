<template>
  <div>
    <div class="profile-header">
      <img v-if="profile.user?.avatar_url" :src="profile.user.avatar_url" class="profile-avatar" />
      <div v-else class="profile-avatar-placeholder">👤</div>
      <div class="profile-info">
        <h2>{{ profile.user?.nickname || profile.user?.username }}</h2>
        <p style="color:#999;">@{{ profile.user?.username }} · {{ profile.user?.role === 'admin' ? '管理员' : '用户' }}</p>
        <p style="color:#999;font-size:13px;">注册于 {{ profile.user?.created_at?.slice(0,10) }}</p>
      </div>
    </div>

    <el-row :gutter="14" style="margin:20px 0;">
      <el-col :span="4" v-for="s in statCards" :key="s.label">
        <el-card shadow="hover" style="text-align:center;padding:8px;">
          <div style="font-size:28px;margin-bottom:4px;">{{ s.icon }}</div>
          <div style="font-size:24px;font-weight:700;color:#1a56db;">{{ s.value }}</div>
          <div style="font-size:13px;color:#999;">{{ s.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <h3 style="margin-bottom:12px;">我的游记</h3>
    <el-table :data="myNotes" border>
      <el-table-column prop="title" label="标题" min-width="150" />
      <el-table-column prop="city" label="城市" width="80" />
      <el-table-column label="评分" width="80">
        <template #default="{ row }">
          <el-rate v-model="row.rating" disabled show-score size="small" />
        </template>
      </el-table-column>
      <el-table-column prop="likes_count" label="点赞" width="60" />
      <el-table-column label="状态" width="80">
        <template #default="{ row }">
          <el-tag size="small" :type="row.status==='draft'?'info':''">{{ row.status === 'draft' ? '草稿' : '已发布' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="时间" width="110">
        <template #default="{ row }">{{ row.created_at?.slice(0,10) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button size="small" @click="$router.push('/notes')">查看</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div style="display:flex;justify-content:center;margin-top:12px;" v-if="myTotal > 10">
      <el-pagination v-model:current-page="myPage" :page-size="10" :total="myTotal" layout="prev, pager, next" @current-change="loadMyNotes" />
    </div>
    <el-empty v-if="myNotes.length === 0" description="还没有发布游记" />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from "vue";
import { profileApi } from "../api";

const profile = reactive<Record<string, any>>({ user: {}, stats: {} });
const myNotes = ref<any[]>([]);
const myPage = ref(1);
const myTotal = ref(0);

const statCards = computed(() => [
  { icon: "📝", value: profile.stats?.notes || 0, label: "游记" },
  { icon: "📄", value: profile.stats?.drafts || 0, label: "草稿" },
  { icon: "⭐", value: profile.stats?.favorites || 0, label: "收藏" },
  { icon: "💬", value: profile.stats?.comments || 0, label: "评论" },
  { icon: "❤️", value: profile.stats?.likes_received || 0, label: "获赞" },
]);

async function loadProfile() {
  try {
    const { data } = await profileApi.get();
    Object.assign(profile, data);
  } catch {}
}

async function loadMyNotes() {
  try {
    const { data } = await profileApi.myNotes("published", myPage.value, 10);
    myNotes.value = data.items || [];
    myTotal.value = data.total || 0;
  } catch {}
}

onMounted(() => { loadProfile(); loadMyNotes(); });
</script>

<style scoped>
.profile-header { display:flex;align-items:center;gap:20px;margin-bottom:8px; }
.profile-avatar { width:80px;height:80px;border-radius:50%;object-fit:cover;border:3px solid #1a56db; }
.profile-avatar-placeholder { width:80px;height:80px;border-radius:50%;background:#e8edff;display:flex;align-items:center;justify-content:center;font-size:36px; }
.profile-info h2 { margin:0 0 4px; }
</style>
