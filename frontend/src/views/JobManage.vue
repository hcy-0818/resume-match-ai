<template>
  <el-card shadow="never" class="app-card">
    <template #header>
      <div class="card-header">
        <span class="card-title">岗位库（{{ store.jobs.length }}）</span>
        <div>
          <el-button size="small" :icon="Upload" @click="importVisible = true">
            批量导入
          </el-button>
          <el-button size="small" type="primary" :icon="Plus" @click="openCreate">
            新增岗位
          </el-button>
        </div>
      </div>
    </template>

    <el-table v-loading="store.loading" :data="store.jobs">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="title" label="岗位" min-width="160" show-overflow-tooltip />
      <el-table-column prop="company" label="公司" width="130" show-overflow-tooltip>
        <template #default="{ row }">{{ row.company || "-" }}</template>
      </el-table-column>
      <el-table-column prop="department" label="部门" width="120" show-overflow-tooltip>
        <template #default="{ row }">{{ row.department || "-" }}</template>
      </el-table-column>
      <el-table-column prop="location" label="地点" width="90">
        <template #default="{ row }">{{ row.location || "-" }}</template>
      </el-table-column>
      <el-table-column prop="description" label="岗位职责" min-width="220" show-overflow-tooltip />
      <el-table-column label="操作" width="160" fixed="right">
        <template #default="{ row }">
          <el-button size="small" type="primary" plain @click="openEdit(row)">编辑</el-button>
          <el-button size="small" type="danger" plain @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>

  <!-- 新增/编辑对话框 -->
  <el-dialog
    v-model="dialogVisible"
    :title="editingId ? '编辑岗位' : '新增岗位'"
    width="640px"
    destroy-on-close
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
      <el-form-item label="岗位名称" prop="title">
        <el-input v-model="form.title" placeholder="如：Python 后端开发工程师" />
      </el-form-item>
      <el-form-item label="公司">
        <el-input v-model="form.company" placeholder="选填" />
      </el-form-item>
      <el-form-item label="部门">
        <el-input v-model="form.department" placeholder="选填" />
      </el-form-item>
      <el-form-item label="工作地点">
        <el-input v-model="form.location" placeholder="选填" />
      </el-form-item>
      <el-form-item label="岗位职责" prop="description">
        <el-input v-model="form.description" type="textarea" :rows="4" />
      </el-form-item>
      <el-form-item label="任职要求">
        <el-input v-model="form.requirements" type="textarea" :rows="4" placeholder="选填" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="dialogVisible = false">取消</el-button>
      <el-button type="primary" :loading="saving" @click="save">保存</el-button>
    </template>
  </el-dialog>

  <!-- 批量导入对话框 -->
  <el-dialog v-model="importVisible" title="批量导入岗位" width="520px" destroy-on-close>
    <el-upload
      drag
      :auto-upload="false"
      :show-file-list="false"
      accept=".json,.csv,.xlsx"
      :on-change="handleImport"
    >
      <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
      <div class="el-upload__text">拖拽文件到此处，或 <em>点击选择</em></div>
      <template #tip>
        <div class="el-upload__tip">
          支持 JSON / CSV / XLSX。字段：title、description（必填），company、department、
          location、requirements（选填）。JSON 格式为岗位对象数组。
        </div>
      </template>
    </el-upload>
    <div v-if="importResult" class="import-result">
      <el-alert
        :type="importResult.failed ? 'warning' : 'success'"
        :closable="false"
        :title="`导入成功 ${importResult.imported} 条，失败 ${importResult.failed} 条`"
      />
      <ul v-if="importResult.errors.length" class="import-errors">
        <li v-for="(error, i) in importResult.errors" :key="i">{{ error }}</li>
      </ul>
    </div>
  </el-dialog>
</template>

<script setup lang="ts">
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from "element-plus";
import { Plus, Upload, UploadFilled } from "@element-plus/icons-vue";
import type { UploadFile } from "element-plus";
import { onMounted, reactive, ref } from "vue";

import * as jobApi from "@/api/job";
import { useJobStore } from "@/stores/jobs";
import type { Job, JobImportResult } from "@/types/job";

const store = useJobStore();

const dialogVisible = ref(false);
const importVisible = ref(false);
const saving = ref(false);
const editingId = ref<number | null>(null);
const formRef = ref<FormInstance>();
const importResult = ref<JobImportResult | null>(null);

const form = reactive({
  title: "",
  company: "",
  department: "",
  location: "",
  description: "",
  requirements: "",
});

const rules: FormRules = {
  title: [{ required: true, message: "请输入岗位名称", trigger: "blur" }],
  description: [{ required: true, message: "请输入岗位职责", trigger: "blur" }],
};

function openCreate() {
  editingId.value = null;
  Object.assign(form, {
    title: "",
    company: "",
    department: "",
    location: "",
    description: "",
    requirements: "",
  });
  dialogVisible.value = true;
}

function openEdit(row: Job) {
  editingId.value = row.id;
  Object.assign(form, {
    title: row.title,
    company: row.company ?? "",
    department: row.department ?? "",
    location: row.location ?? "",
    description: row.description,
    requirements: row.requirements ?? "",
  });
  dialogVisible.value = true;
}

async function save() {
  await formRef.value?.validate();
  saving.value = true;
  try {
    const payload = { ...form };
    if (editingId.value) {
      await jobApi.updateJob(editingId.value, payload);
      ElMessage.success("岗位已更新");
    } else {
      await jobApi.createJob(payload);
      ElMessage.success("岗位已创建");
    }
    dialogVisible.value = false;
    await store.refresh();
  } finally {
    saving.value = false;
  }
}

async function remove(row: Job) {
  await ElMessageBox.confirm(`确定删除岗位「${row.title}」吗？`, "删除确认", {
    type: "warning",
  });
  await jobApi.deleteJob(row.id);
  ElMessage.success("删除成功");
  await store.refresh();
}

async function handleImport(file: UploadFile) {
  if (!file.raw) return;
  importResult.value = await jobApi.importJobs(file.raw);
  await store.refresh();
}

onMounted(() => store.refresh());
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.import-result {
  margin-top: 12px;
}
.import-errors {
  margin: 8px 0 0;
  padding-left: 18px;
  font-size: 12px;
  color: #f56c6c;
  max-height: 120px;
  overflow: auto;
}
</style>
