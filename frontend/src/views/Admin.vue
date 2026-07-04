<template>
  <div>
    <h3 style="margin-bottom:16px;">⚙️ 管理后台</h3>
    <el-tabs v-model="tab">
      <el-tab-pane label="📊 仪表盘" name="dashboard">
        <el-row :gutter="16">
          <el-col :span="4" v-for="s in stats" :key="s.label">
            <el-card shadow="hover" style="text-align:center;padding:8px;">
              <div style="font-size:32px;margin-bottom:4px;">{{ s.icon }}</div>
              <div style="font-size:28px;font-weight:700;color:#1a56db;">{{ s.value }}</div>
              <div style="font-size:13px;color:#999;">{{ s.label }}</div>
            </el-card>
          </el-col>
        </el-row>
      </el-tab-pane>
      <!-- ======== 城市管理 ======== -->
      <el-tab-pane label="城市管理" name="cities">
        <div style="margin-bottom:12px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;">
          <el-input v-model="newCity.name" placeholder="城市名" style="width:120px;" />
          <el-input v-model="newCity.country" placeholder="国家" style="width:90px;" />
          <el-input v-model="newCity.province" placeholder="省份" style="width:90px;" />
          <el-select v-model="newCity.region" placeholder="地区" style="width:100px;" @change="newCity.subregion=''">
            <el-option v-for="r in regions" :key="r" :label="r" :value="r" />
          </el-select>
          <el-select v-model="newCity.subregion" placeholder="子区域" style="width:100px;">
            <el-option v-for="s in subregions" :key="s" :label="s" :value="s" />
          </el-select>
          <el-input v-model="newCity.description" placeholder="描述" style="width:180px;" />
          <el-upload :show-file-list="false" :before-upload="(f:any) => uploadAndAppend(f, 'cityImg')" accept="image/*" style="display:inline-block;">
            <el-button size="small">📷 上传</el-button>
          </el-upload>
          <span style="font-size:12px;color:#999;">{{ getImgs('cityImg').length }} 张</span>
          <el-button type="primary" @click="addCity">添加</el-button>
        </div>
        <div v-if="getImgs('cityImg').length" class="img-strip">
          <div v-for="(url, i) in getImgs('cityImg')" :key="i" class="img-item">
            <img :src="url" />
            <span class="img-del" @click="removeImg('cityImg', i)">✕</span>
          </div>
        </div>
        <el-table :data="cities" border style="margin-top:8px;">
          <el-table-column prop="id" label="ID" width="55" />
          <el-table-column label="图片" width="70">
            <template #default="{ row }">
              <img v-if="parseImgs(row.image_url)[0]" :src="parseImgs(row.image_url)[0]" style="width:40px;height:40px;border-radius:6px;object-fit:cover;" />
            </template>
          </el-table-column>
          <el-table-column prop="name" label="名称" width="80" />
          <el-table-column label="省份/国家" width="120">
            <template #default="{ row }">{{ row.province }}/{{ row.country }}</template>
          </el-table-column>
          <el-table-column label="地区" width="80">
            <template #default="{ row }">{{ row.region || '-' }}/{{ row.subregion || '-' }}</template>
          </el-table-column>
          <el-table-column prop="description" label="描述" />
          <el-table-column label="操作" width="170">
            <template #default="{ row }">
              <el-button size="small" type="primary" @click="openCityEdit(row)">编辑</el-button>
              <el-button size="small" type="danger" @click="delCity(row.id)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- ======== 景点管理 ======== -->
      <el-tab-pane label="景点管理" name="attractions">
        <div style="margin-bottom:12px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;">
          <el-select v-model="selCityId" placeholder="选择城市" style="width:130px;">
            <el-option v-for="c in cities" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
          <el-input v-model="attrForm.name" placeholder="景点名" style="width:120px;" />
          <el-input v-model="attrForm.price" placeholder="票价" style="width:80px;" />
          <el-input v-model="attrForm.rating" placeholder="评分" style="width:70px;" />
          <el-upload :show-file-list="false" :before-upload="(f:any) => uploadAndAppend(f, 'attrImg')" accept="image/*" style="display:inline-block;">
            <el-button size="small">📷 上传图片</el-button>
          </el-upload>
          <span style="font-size:12px;color:#999;">{{ getImgs('attrImg').length }} 张</span>
          <el-button type="primary" @click="addAttraction">添加景点</el-button>
        </div>
        <div v-if="getImgs('attrImg').length" class="img-strip">
          <div v-for="(url, i) in getImgs('attrImg')" :key="i" class="img-item">
            <img :src="url" />
            <span class="img-del" @click="removeImg('attrImg', i)">✕</span>
          </div>
        </div>
        <el-table :data="attractions" border style="margin-top:8px;">
          <el-table-column prop="id" label="ID" width="55" />
          <el-table-column label="图片" width="70">
            <template #default="{ row }">
              <img v-if="parseImgs(row.image_url)[0]" :src="parseImgs(row.image_url)[0]" style="width:40px;height:40px;border-radius:6px;object-fit:cover;" />
            </template>
          </el-table-column>
          <el-table-column prop="name" label="名称" />
          <el-table-column prop="rating" label="评分" width="65" />
          <el-table-column prop="price" label="票价" width="70" />
          <el-table-column label="操作" width="170">
            <template #default="{ row }">
              <el-button size="small" type="primary" @click="openAttrEdit(row)">编辑</el-button>
              <el-button size="small" type="danger" @click="delAttr(row.id)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- ======== 知识库 ======== -->
      <el-tab-pane label="知识库" name="knowledge">
        <el-table :data="docs" border>
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column prop="filename" label="文件名" />
          <el-table-column prop="file_type" label="类型" width="80" />
          <el-table-column label="操作" width="80">
            <template #default="{ row }"><el-button size="small" type="danger" @click="delDoc(row.id)">删除</el-button></template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- ======== 用户管理 ======== -->
      <el-tab-pane label="用户管理" name="users">
        <el-table :data="users" border>
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column prop="username" label="用户名" width="120" />
          <el-table-column label="昵称" width="120">
            <template #default="{ row }">{{ row.nickname || '-' }}</template>
          </el-table-column>
          <el-table-column prop="phone" label="手机号" width="130" />
          <el-table-column prop="role" label="角色" width="80">
            <template #default="{ row }"><el-tag :type="row.role==='admin'?'danger':''" size="small">{{ row.role }}</el-tag></template>
          </el-table-column>
          <el-table-column label="状态" width="120">
            <template #default="{ row }">
              <el-tag v-if="row.is_banned" type="danger" size="small">封禁至 {{ row.ban_until?.slice(0,10) }}</el-tag>
              <el-tag v-else type="success" size="small">正常</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" min-width="200">
            <template #default="{ row }">
              <template v-if="row.role !== 'admin'">
                <el-button v-if="!row.is_banned" size="small" type="warning" @click="banUser(row)">封禁</el-button>
                <el-button v-else size="small" type="success" @click="unbanUser(row)">解封</el-button>
              </template>
              <span v-else style="color:#999;">-</span>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- ======== 内容管理 ======== -->
      <el-tab-pane label="内容管理" name="content">
        <h4 style="margin-bottom:8px;">📝 游记管理</h4>
        <el-table :data="allNotes" border style="margin-bottom:16px;">
          <el-table-column prop="id" label="ID" width="55" />
          <el-table-column prop="title" label="标题" min-width="140" />
          <el-table-column prop="city" label="城市" width="80" />
          <el-table-column label="作者" width="100">
            <template #default="{ row }">{{ row.username }}</template>
          </el-table-column>
          <el-table-column label="时间" width="110">
            <template #default="{ row }">{{ row.created_at?.slice(0,10) }}</template>
          </el-table-column>
          <el-table-column label="点赞" width="60">
            <template #default="{ row }">{{ row.likes_count }}</template>
          </el-table-column>
          <el-table-column label="操作" width="80">
            <template #default="{ row }"><el-button size="small" type="danger" @click="adminDelNote(row)">删除</el-button></template>
          </el-table-column>
        </el-table>

        <h4 style="margin-bottom:8px;">💬 评论管理</h4>
        <el-table :data="allComments" border>
          <el-table-column prop="id" label="ID" width="55" />
          <el-table-column prop="content" label="内容" min-width="180" />
          <el-table-column label="评论者" width="100">
            <template #default="{ row }">{{ row.username }}</template>
          </el-table-column>
          <el-table-column label="时间" width="110">
            <template #default="{ row }">{{ row.created_at?.slice(0,10) }}</template>
          </el-table-column>
          <el-table-column label="操作" width="80">
            <template #default="{ row }"><el-button size="small" type="danger" @click="adminDelComment(row)">删除</el-button></template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <!-- ======== 城市编辑弹窗 ======== -->
    <el-dialog v-model="cityEditVisible" title="编辑城市" width="550px">
      <el-form label-position="top">
        <el-form-item label="城市名"><el-input v-model="cityEdit.name" /></el-form-item>
        <el-form-item label="国家"><el-input v-model="cityEdit.country" /></el-form-item>
        <el-form-item label="省份"><el-input v-model="cityEdit.province" /></el-form-item>
        <el-form-item label="地区"><el-select v-model="cityEdit.region" style="width:100%"><el-option v-for="r in regions" :key="r" :value="r" /></el-select></el-form-item>
        <el-form-item label="子区域"><el-select v-model="cityEdit.subregion" style="width:100%"><el-option v-for="s in subregionOptions" :key="s" :value="s" /></el-select></el-form-item>
        <el-form-item label="描述"><el-input v-model="cityEdit.description" type="textarea" :rows="3" /></el-form-item>
        <el-form-item label="图片管理">
          <div class="img-strip" style="margin-bottom:8px;">
            <div v-for="(url, i) in cityEditImgs" :key="i" class="img-item">
              <img :src="url" />
              <span class="img-del" @click="cityEditImgs.splice(i,1)">✕</span>
            </div>
          </div>
          <el-upload :show-file-list="false" :before-upload="(f:any) => uploadEditImg(f, 'city')" accept="image/*" multiple style="display:inline-block;">
            <el-button size="small">📷 添加图片</el-button>
          </el-upload>
          <span style="font-size:12px;color:#999;margin-left:8px;">{{ cityEditImgs.length }} 张</span>
        </el-form-item>
      </el-form>
      <template #footer><el-button @click="cityEditVisible = false">取消</el-button><el-button type="primary" @click="saveCityEdit" :loading="saving">保存</el-button></template>
    </el-dialog>

    <!-- ======== 景点编辑弹窗 ======== -->
    <el-dialog v-model="attrEditVisible" title="编辑景点" width="550px">
      <el-form label-position="top">
        <el-form-item label="景点名"><el-input v-model="attrEdit.name" /></el-form-item>
        <el-form-item label="所属城市">
          <el-select v-model="attrEdit.city_id" style="width:100%">
            <el-option v-for="c in cities" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述"><el-input v-model="attrEdit.description" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="票价"><el-input v-model="attrEdit.price" /></el-form-item>
        <el-form-item label="评分"><el-input-number v-model="attrEdit.rating" :min="0" :max="5" :step="0.1" /></el-form-item>
        <el-form-item label="开放时间"><el-input v-model="attrEdit.open_time" /></el-form-item>
        <el-form-item label="图片管理">
          <div class="img-strip" style="margin-bottom:8px;">
            <div v-for="(url, i) in attrEditImgs" :key="i" class="img-item">
              <img :src="url" />
              <span class="img-del" @click="attrEditImgs.splice(i,1)">✕</span>
            </div>
          </div>
          <el-upload :show-file-list="false" :before-upload="(f:any) => uploadEditImg(f, 'attr')" accept="image/*" multiple style="display:inline-block;">
            <el-button size="small">📷 添加图片</el-button>
          </el-upload>
          <span style="font-size:12px;color:#999;margin-left:8px;">{{ attrEditImgs.length }} 张</span>
        </el-form-item>
      </el-form>
      <template #footer><el-button @click="attrEditVisible = false">取消</el-button><el-button type="primary" @click="saveAttrEdit" :loading="saving">保存</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from "vue";
import { cityApi, contentApi, aiApi, adminApi } from "../api";
import { ElMessage, ElMessageBox } from "element-plus";

const tab = ref("dashboard");
const cities = ref<any[]>([]);
const stats = ref<any[]>([]);
const attractions = ref<any[]>([]);
const docs = ref<any[]>([]);
const users = ref<any[]>([]);
const allNotes = ref<any[]>([]);
const allComments = ref<any[]>([]);
const selCityId = ref<number | null>(null);
const saving = ref(false);
const newCity = reactive<Record<string, any>>({ name: "", country: "中国", province: "", description: "", region: "亚洲", subregion: "东亚", _imgs: [] as string[] });

const regions = ["亚洲","欧洲","美洲","大洋洲","非洲"];
const regionSubMap: Record<string, string[]> = {
  "亚洲": ["东亚","东南亚","南亚","西亚","中亚","北亚"],
  "欧洲": ["西欧","东欧","南欧","北欧","中欧"],
  "非洲": ["北非","西非","中非","东非","南非"],
  "大洋洲": ["澳新区域","太平洋群岛"],
  "美洲": ["北美洲","中美洲","加勒比群岛","南美洲"],
};
const subregions = computed(() => regionSubMap[newCity.region] || []);
const subregionOptions = computed(() => regionSubMap[cityEdit.region] || []);
const attrForm = reactive<Record<string, any>>({ name: "", price: "免费", rating: "4.5", description: "", address: "", _imgs: [] as string[] });

// Helpers
function parseImgs(raw: string): string[] {
  if (!raw) return [];
  try { const arr = JSON.parse(raw); return Array.isArray(arr) ? arr : []; }
  catch { return raw.split(",").map((s: string) => s.trim()).filter(Boolean); }
}
function toJson(arr: string[]): string { return JSON.stringify(arr); }
function getImgs(target: string): string[] {
  if (target === "cityImg") return newCity._imgs || [];
  return attrForm._imgs || [];
}
function removeImg(target: string, i: number) {
  if (target === "cityImg") newCity._imgs.splice(i, 1);
  else attrForm._imgs.splice(i, 1);
}

// City edit state
const cityEditVisible = ref(false);
const cityEdit = reactive({ id: 0, name: "", country: "", province: "", description: "", region: "", subregion: "" });
const cityEditImgs = ref<string[]>([]);
function openCityEdit(row: any) {
  cityEdit.id = row.id; cityEdit.name = row.name; cityEdit.country = row.country || ""; cityEdit.province = row.province;
  cityEdit.region = row.region || ""; cityEdit.subregion = row.subregion || "";
  cityEdit.description = row.description || "";
  cityEditImgs.value = parseImgs(row.image_url);
  cityEditVisible.value = true;
}
async function saveCityEdit() {
  saving.value = true;
  try {
    await cityApi.update(cityEdit.id, { name: cityEdit.name, country: cityEdit.country, province: cityEdit.province, region: cityEdit.region, subregion: cityEdit.subregion, description: cityEdit.description, image_url: toJson(cityEditImgs.value) });
    ElMessage.success("已更新");
    cityEditVisible.value = false; load();
  } catch (e: any) { ElMessage.error(e.response?.data?.detail || "更新失败"); }
  finally { saving.value = false; }
}

// Attraction edit state
const attrEditVisible = ref(false);
const attrEdit = reactive({ id: 0, name: "", description: "", price: "免费", rating: 4.5, open_time: "全天", city_id: 0 });
const attrEditImgs = ref<string[]>([]);
function openAttrEdit(row: any) {
  attrEdit.id = row.id; attrEdit.name = row.name; attrEdit.description = row.description || "";
  attrEdit.price = row.price || "免费"; attrEdit.rating = row.rating || 4.5;
  attrEdit.open_time = row.open_time || "全天"; attrEdit.city_id = row.city_id || 0;
  attrEditImgs.value = parseImgs(row.image_url);
  attrEditVisible.value = true;
}
async function saveAttrEdit() {
  saving.value = true;
  try {
    const token = localStorage.getItem("token");
    const res = await fetch(`/api/attractions/${attrEdit.id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ name: attrEdit.name, description: attrEdit.description, price: attrEdit.price, rating: attrEdit.rating, open_time: attrEdit.open_time, image_url: toJson(attrEditImgs.value), city_id: attrEdit.city_id }),
    });
    if (res.ok) { ElMessage.success("已更新"); attrEditVisible.value = false; load(); }
    else { const data = await res.json(); ElMessage.error(data.detail || "更新失败"); }
  } catch (e: any) { console.error("[admin] save-attr error:", e); ElMessage.error("更新失败"); }
  finally { saving.value = false; }
}

async function load() {
  try {
    const [cRes, aRes, dRes, uRes] = await Promise.all([cityApi.list(), contentApi.attractions(), aiApi.knowledgeList(), adminApi.listUsers()]);
    cities.value = cRes.data; attractions.value = aRes.data; docs.value = dRes.data; users.value = uRes.data;
    fetchDashboard();
  } catch (e: any) { console.error("[admin] load error:", e); }
}

async function fetchDashboard() {
  try {
    const token = localStorage.getItem("token") || "";
    const res = await fetch("/api/auth/admin/dashboard", { headers: { Authorization: `Bearer ${token}` } });
    const d = await res.json();
    stats.value = [
      { icon: "👥", value: d.total_users, label: "用户" },
      { icon: "🏙️", value: d.total_cities, label: "城市" },
      { icon: "🏛️", value: d.total_attractions, label: "景点" },
      { icon: "📝", value: d.total_notes, label: "游记" },
      { icon: "💬", value: d.total_comments, label: "评论" },
      { icon: "🚫", value: d.banned_users, label: "封禁" },
    ];
  } catch (e: any) { console.error("[admin] fetch-dashboard error:", e); }
}

async function addCity() {
  if (!newCity.name.trim()) { ElMessage.warning("请输入城市名"); return; }
  if (!newCity.country.trim()) { ElMessage.warning("请输入国家"); return; }
  if (!newCity.province.trim()) { ElMessage.warning("请输入省份"); return; }
  if (!newCity.description.trim()) { ElMessage.warning("请输入描述"); return; }
  try {
    await cityApi.create({ name: newCity.name, country: newCity.country, province: newCity.province, region: newCity.region, subregion: newCity.subregion, description: newCity.description, image_url: toJson(newCity._imgs || []) });
    ElMessage.success("已添加");
    newCity.name = newCity.province = newCity.description = ""; newCity.country = "中国"; newCity.region = "亚洲"; newCity.subregion = "东亚"; newCity._imgs = [];
    load();
  } catch (e: any) { console.error("[admin] add-city error:", e); ElMessage.error(e.response?.data?.detail || "添加失败"); }
}
async function delCity(id: number) {
  try { await ElMessageBox.confirm("确定删除这个城市吗？关联景点和餐厅也会被删除。", "确认", { type: "warning" }); } catch { return; }
  try { await cityApi.delete(id); ElMessage.success("已删除"); load(); }
  catch (e: any) { console.error("[admin] del-city error:", e); ElMessage.error("删除失败"); }
}

async function addAttraction() {
  if (!selCityId.value) { ElMessage.warning("请选择城市"); return; }
  if (!attrForm.name.trim()) { ElMessage.warning("请输入景点名"); return; }
  try {
    const token = localStorage.getItem("token");
    const res = await fetch("/api/attractions", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ name: attrForm.name, price: attrForm.price, rating: attrForm.rating, image_url: toJson(attrForm._imgs || []), city_id: selCityId.value, lat: 0, lng: 0, open_time: "全天", description: attrForm.description || "", address: attrForm.address || "" }),
    });
    if (res.ok) {
      ElMessage.success("已添加");
      attrForm.name = attrForm.price = attrForm.description = attrForm.address = ""; attrForm.rating = "4.5"; attrForm._imgs = [];
      load();
    } else {
      const data = await res.json();
      ElMessage.error(data.detail || "添加失败");
    }
  } catch (e: any) { console.error("[admin] add-attraction error:", e); ElMessage.error("添加失败"); }
}
async function delAttr(id: number) {
  try { await ElMessageBox.confirm("确定删除这个景点吗？", "确认", { type: "warning" }); } catch { return; }
  try {
    const res = await fetch(`/api/attractions/${id}`, { method: "DELETE", headers: { Authorization: `Bearer ${localStorage.getItem("token")}` } });
    if (res.ok) { ElMessage.success("已删除"); load(); }
    else ElMessage.error("删除失败");
  } catch (e: any) { console.error("[admin] del-attr error:", e); ElMessage.error("删除失败"); }
}

// Upload handlers
async function doUpload(file: File): Promise<string | null> {
  const valid = ["image/jpeg","image/png","image/gif","image/webp"];
  if (!valid.includes(file.type)) { ElMessage.warning("仅支持 JPG、PNG、GIF、WebP 格式"); return null; }
  if (file.size > 20 * 1024 * 1024) { ElMessage.warning("图片大小不能超过 20MB"); return null; }
  const fd = new FormData(); fd.append("file", file);
  const token = localStorage.getItem("token") || "";
  try {
    const res = await fetch("/api/upload", { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: fd });
    const data = await res.json();
    if (res.ok) return data.url;
    ElMessage.error(data.detail || "上传失败");
  } catch { ElMessage.error("上传失败"); }
  return null;
}

async function uploadAndAppend(file: File, target: string) {
  const url = await doUpload(file);
  if (url) {
    if (target === "cityImg") newCity._imgs.push(url);
    else attrForm._imgs.push(url);
    ElMessage.success("图片已添加");
  }
}

async function uploadEditImg(file: File, type: string) {
  const url = await doUpload(file);
  if (url) {
    if (type === "city") cityEditImgs.value.push(url);
    else attrEditImgs.value.push(url);
    ElMessage.success("图片已添加");
  }
}

async function delDoc(id: number) {
  try { await aiApi.deleteKnowledge(id); ElMessage.success("已删除"); load(); }
  catch (e: any) { console.error("[admin] del-doc error:", e); ElMessage.error("删除失败"); }
}

async function banUser(row: any) {
  try {
    const { value: days } = await ElMessageBox.prompt("请输入封禁天数", "封禁用户", { inputValue: "7", inputPattern: /^\d+$/, inputErrorMessage: "请输入数字" });
    if (!days) return;
    await adminApi.banUser(row.id, Number(days));
    ElMessage.success(`已封禁 ${row.username} ${days} 天`); load();
  } catch {}
}
async function unbanUser(row: any) { await adminApi.unbanUser(row.id); ElMessage.success(`已解封 ${row.username}`); load(); }

async function loadContent() {
  try {
    const token = localStorage.getItem("token") || "";
    const [notesRes, commentsRes] = await Promise.all([
      fetch("/api/notes?page_size=100", { headers: { Authorization: `Bearer ${token}` } }).then(r => r.json()),
      fetch("/api/notes/1/comments", { headers: { Authorization: `Bearer ${token}` } }).then(r => r.json()),
    ]);
    allNotes.value = notesRes.items || notesRes || [];
    // For comments we load them lazily - just an initial empty
    allComments.value = [];
  } catch (e: any) { console.error("[admin] load content error:", e); }
}

async function loadAllContent() {
  try {
    const token = localStorage.getItem("token") || "";
    // Load all notes
    const notesRes = await fetch("/api/notes?page_size=100", { headers: { Authorization: `Bearer ${token}` } });
    const notesData = await notesRes.json();
    allNotes.value = notesData.items || notesData || [];

    // Load comments for all notes
    const commentList: any[] = [];
    for (const n of allNotes.value.slice(0, 20)) {
      try {
        const cRes = await fetch(`/api/notes/${n.id}/comments`, { headers: { Authorization: `Bearer ${token}` } });
        const cData = await cRes.json();
        for (const c of (Array.isArray(cData) ? cData : [])) {
          commentList.push(c);
        }
      } catch {}
    }
    allComments.value = commentList;
  } catch (e: any) { console.error("[admin] load all content error:", e); }
}

async function adminDelNote(row: any) {
  try { await ElMessageBox.confirm("确定删除这篇游记吗？相关评论也会删除。", "确认", { type: "warning" }); } catch { return; }
  try {
    await adminApi.deleteNote(row.id);
    ElMessage.success("已删除");
    loadAllContent();
  } catch (e: any) { ElMessage.error(e.response?.data?.detail || "删除失败"); }
}

async function adminDelComment(row: any) {
  try { await ElMessageBox.confirm("确定删除这条评论吗？", "确认", { type: "warning" }); } catch { return; }
  try {
    await adminApi.deleteComment(row.id);
    ElMessage.success("已删除");
    loadAllContent();
  } catch (e: any) { ElMessage.error(e.response?.data?.detail || "删除失败"); }
}

onMounted(load);
watch(tab, (v) => { if (v === "content") loadAllContent(); });
</script>

<style scoped>
.img-strip { display:flex;flex-wrap:wrap;gap:6px; }
.img-item { position:relative;width:64px;height:64px;border-radius:8px;overflow:hidden;border:1px solid #e0e0e0; }
.img-item img { width:100%;height:100%;object-fit:cover; }
.img-del { position:absolute;top:2px;right:2px;width:18px;height:18px;background:rgba(255,0,0,.8);color:#fff;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:11px;cursor:pointer;opacity:0;transition:opacity .15s; }
.img-item:hover .img-del { opacity:1; }
</style>
