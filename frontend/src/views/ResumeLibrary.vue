<template>
  <div>
    <!-- 统计卡片 -->
    <div class="stats">
      <div class="stat-card" v-for="stat in stats" :key="stat.label">
        <div class="stat-icon" :style="{ background: stat.bg, color: stat.color }">
          <el-icon :size="20"><component :is="stat.icon" /></el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-value">{{ stat.value }}</div>
          <div class="stat-label">{{ stat.label }}</div>
        </div>
      </div>
    </div>

    <!-- 上传区 -->
    <el-card shadow="never" class="app-card upload-card">
      <el-upload
        drag
        class="upload-zone"
        :auto-upload="false"
        :show-file-list="false"
        accept=".pdf,.docx,.png,.jpg,.jpeg"
        :on-change="handleUpload"
      >
        <div class="upload-icon">
          <el-icon :size="30"><UploadFilled /></el-icon>
        </div>
        <div class="upload-text">拖拽简历到此处，或 <em>点击上传</em></div>
        <div class="upload-tip">
          支持 PDF / Word / PNG / JPG · 扫描件自动视觉识别 · 单文件 ≤ 10MB
        </div>
      </el-upload>
    </el-card>

    <!-- 简历列表 -->
    <el-card shadow="never" class="app-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">简历列表</span>
          <el-button :icon="Refresh" circle size="small" @click="load" />
        </div>
      </template>
      <el-table v-loading="loading" :data="resumes">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="filename" label="文件名" min-width="200" show-overflow-tooltip />
        <el-table-column label="类型" width="90">
          <template #default="{ row }">
            <el-tag size="small" type="info" effect="plain">{{ row.file_type.toUpperCase() }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="解析状态" width="110">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'done'" size="small" type="success" effect="light">
              <span class="tag-dot ok" />已完成
            </el-tag>
            <el-tag v-else-if="row.status === 'processing'" size="small" type="warning" effect="light">
              <span class="tag-dot spin" />解析中
            </el-tag>
            <el-tooltip v-else :content="row.error_message || '解析失败'" placement="top">
              <el-tag size="small" type="danger" effect="light">
                <span class="tag-dot err" />失败
              </el-tag>
            </el-tooltip>
          </template>
        </el-table-column>
        <el-table-column label="匹配状态" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.match_status === 'done'" size="small" type="primary" effect="light">
              已匹配
            </el-tag>
            <el-tag v-else-if="row.match_status === 'running'" size="small" type="warning" effect="light">
              匹配中
            </el-tag>
            <el-tag v-else size="small" type="info" effect="plain">未匹配</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="上传时间" width="160">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" plain @click="view(row)">查看</el-button>
            <el-button
              size="small"
              type="success"
              plain
              :disabled="row.status !== 'done'"
              @click="match(row)"
            >
              匹配
            </el-button>
            <el-button size="small" type="danger" plain @click="remove(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ElMessage, ElMessageBox } from "element-plus";
import type { UploadFile } from "element-plus";
import {
  Briefcase,
  Checked,
  Connection,
  Document,
  Refresh,
  UploadFilled,
} from "@element-plus/icons-vue";
import { computed, onMounted, onUnmounted, ref } from "vue";
import { useRouter } from "vue-router";

import * as resumeApi from "@/api/resume";
import { useJobStore } from "@/stores/jobs";
import type { ResumeOut } from "@/types/resume";
import { formatDate } from "@/utils/format";

const router = useRouter();
const jobStore = useJobStore();
const resumes = ref<ResumeOut[]>([]);
const loading = ref(false);
let pollTimer: number | undefined;

const stats = computed(() => [
  {
    label: "简历总数",
    value: resumes.value.length,
    icon: Document,
    bg: "rgba(79,70,229,0.12)",
    color: "#4f46e5",
  },
  {
    label: "解析完成",
    value: resumes.value.filter((r) => r.status === "done").length,
    icon: Checked,
    bg: "rgba(16,185,129,0.12)",
    color: "#10b981",
  },
  {
    label: "已匹配",
    value: resumes.value.filter((r) => r.match_status === "done").length,
    icon: Connection,
    bg: "rgba(245,158,11,0.14)",
    color: "#f59e0b",
  },
  {
    label: "岗位总数",
    value: jobStore.jobs.length,
    icon: Briefcase,
    bg: "rgba(124,58,237,0.12)",
    color: "#7c3aed",
  },
]);

async function load() {
  loading.value = true;
  try {
    resumes.value = await resumeApi.listResumes();
    ensurePolling();
  } finally {
    loading.value = false;
  }
}

/** Poll every 3s while any resume or match is still in flight. */
function ensurePolling() {
  const busy = resumes.value.some(
    (r) => r.status === "processing" || r.match_status === "running",
  );
  if (busy && pollTimer === undefined) {
    pollTimer = window.setInterval(load, 3000);
  } else if (!busy && pollTimer !== undefined) {
    window.clearInterval(pollTimer);
    pollTimer = undefined;
  }
}

async function handleUpload(file: UploadFile) {
  if (!file.raw) return;
  const ext = file.name.toLowerCase().split(".").pop();
  if (!["pdf", "docx", "png", "jpg", "jpeg"].includes(ext ?? "")) {
    ElMessage.error("仅支持 PDF / DOCX / PNG / JPG 格式");
    return;
  }
  await resumeApi.uploadResume(file.raw);
  ElMessage.success(`《${file.name}》已上传，AI 正在解析...`);
  await load();
}

function view(row: ResumeOut) {
  router.push(`/resumes/${row.id}`);
}

async function match(row: ResumeOut) {
  await resumeApi.startMatch(row.id);
  ElMessage.success("匹配任务已启动，正在分析岗位匹配度...");
  await load();
  router.push(`/resumes/${row.id}`);
}

async function remove(row: ResumeOut) {
  await ElMessageBox.confirm(`确定删除简历《${row.filename}》及其匹配记录吗？`, "删除确认", {
    type: "warning",
  });
  await resumeApi.deleteResume(row.id);
  ElMessage.success("删除成功");
  await load();
}

onMounted(() => {
  load();
  jobStore.refresh();
});
onUnmounted(() => {
  if (pollTimer !== undefined) window.clearInterval(pollTimer);
});
</script>

<style scoped>
.stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 16px;
}
.stat-card {
  background: #fff;
  border-radius: var(--app-card-radius);
  box-shadow: var(--app-shadow-1);
  padding: 18px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--app-shadow-2);
}
.stat-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.stat-value {
  font-size: 24px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: #1e293b;
  line-height: 1.1;
}
.stat-label {
  font-size: 12px;
  color: #94a3b8;
  margin-top: 3px;
}
.upload-card {
  margin-bottom: 16px;
}
.upload-zone :deep(.el-upload) {
  width: 100%;
}
.upload-zone :deep(.el-upload-dragger) {
  border: 2px dashed transparent;
  background:
    linear-gradient(#fff, #fff) padding-box,
    var(--brand-gradient) border-box;
  border-radius: var(--app-card-radius);
  padding: 36px 20px;
  transition: all 0.25s ease;
}
.upload-zone :deep(.el-upload-dragger:hover) {
  box-shadow: var(--app-shadow-3);
  transform: translateY(-2px);
}
.upload-icon {
  width: 62px;
  height: 62px;
  margin: 0 auto 12px;
  border-radius: 18px;
  background: var(--brand-gradient);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8px 20px rgba(124, 58, 237, 0.35);
}
.upload-text {
  font-size: 15px;
  color: #334155;
}
.upload-text em {
  color: var(--el-color-primary);
  font-style: normal;
  font-weight: 600;
}
.upload-tip {
  margin-top: 8px;
  font-size: 12px;
  color: #94a3b8;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.tag-dot {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  margin-right: 5px;
  vertical-align: middle;
}
.tag-dot.ok {
  background: #10b981;
}
.tag-dot.err {
  background: #ef4444;
}
.tag-dot.spin {
  background: #f59e0b;
  animation: blink 1.2s ease-in-out infinite;
}
@keyframes blink {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.3;
  }
}
@media (max-width: 900px) {
  .stats {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
