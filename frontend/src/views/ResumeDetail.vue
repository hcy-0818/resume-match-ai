<template>
  <div v-loading="loading">
    <el-page-header content="简历详情" @back="$router.push('/resumes')" class="page-header" />

    <!-- 解析结果 -->
    <el-card shadow="never" class="app-card section">
      <template #header>
        <div class="card-header">
          <span class="card-title">AI 解析结果</span>
          <div>
            <el-tag v-if="detail?.status === 'done'" type="success" size="small">解析完成</el-tag>
            <el-tag v-else-if="detail?.status === 'processing'" type="warning" size="small">
              解析中...
            </el-tag>
            <el-tag v-else type="danger" size="small">
              {{ detail?.error_message || "解析失败" }}
            </el-tag>
          </div>
        </div>
      </template>

      <el-empty v-if="detail?.status !== 'done'" description="等待解析完成" />
      <template v-else-if="parsed">
        <div class="profile-head">
          <div class="avatar">{{ (parsed.name || "?").slice(0, 1) }}</div>
          <div>
            <div class="profile-name">{{ parsed.name }}</div>
            <div class="profile-sub">
              {{ parsed.city || "未知城市" }} ·
              {{ parsed.years_of_experience != null ? `${parsed.years_of_experience} 年经验` : "经验未知" }}
            </div>
          </div>
        </div>
        <el-descriptions :column="2" border size="small" class="basic">
          <el-descriptions-item label="姓名">{{ parsed.name }}</el-descriptions-item>
          <el-descriptions-item label="工作年限">
            {{ parsed.years_of_experience != null ? `${parsed.years_of_experience} 年` : "-" }}
          </el-descriptions-item>
          <el-descriptions-item label="电话">
            <span class="contact">
              {{ revealed?.phone || parsed.phone || "-" }}
              <el-button
                v-if="parsed.phone"
                link
                size="small"
                :icon="revealed ? Hide : View"
                :title="revealed ? '隐藏联系方式' : '查看完整联系方式'"
                @click="toggleReveal"
              />
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="邮箱">
            <span class="contact">
              {{ revealed?.email || parsed.email || "-" }}
              <el-button
                v-if="parsed.email"
                link
                size="small"
                :icon="revealed ? Hide : View"
                :title="revealed ? '隐藏联系方式' : '查看完整联系方式'"
                @click="toggleReveal"
              />
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="城市">{{ parsed.city || "-" }}</el-descriptions-item>
          <el-descriptions-item label="文件">{{ detail?.filename }}</el-descriptions-item>
        </el-descriptions>

        <h4 class="block-title">技能标签</h4>
        <div v-if="parsed.skills.length" class="skill-tags">
          <el-tag v-for="skill in parsed.skills" :key="skill" size="small" effect="plain">
            {{ skill }}
          </el-tag>
        </div>
        <el-empty v-else description="未提取到技能" :image-size="40" />

        <h4 class="block-title">教育经历</h4>
        <el-timeline v-if="parsed.education.length">
          <el-timeline-item
            v-for="(edu, i) in parsed.education"
            :key="i"
            :timestamp="period(edu.start_date, edu.end_date)"
          >
            <b>{{ edu.school }}</b> · {{ edu.degree }} · {{ edu.major }}
          </el-timeline-item>
        </el-timeline>
        <el-empty v-else description="未提取到教育经历" :image-size="40" />

        <h4 class="block-title">工作经历</h4>
        <el-timeline v-if="parsed.work_experience.length">
          <el-timeline-item
            v-for="(work, i) in parsed.work_experience"
            :key="i"
            :timestamp="period(work.start_date, work.end_date)"
          >
            <b>{{ work.company }}</b> · {{ work.position }}
            <div class="desc">{{ work.description }}</div>
          </el-timeline-item>
        </el-timeline>
        <el-empty v-else description="未提取到工作经历" :image-size="40" />

        <h4 class="block-title">项目经历</h4>
        <div v-if="parsed.projects.length" class="project-list">
          <el-card v-for="(project, i) in parsed.projects" :key="i" shadow="never" class="project">
            <div class="project-head">
              <b>{{ project.name }}</b>
              <span v-if="project.role" class="role">{{ project.role }}</span>
            </div>
            <div v-if="project.tech_stack.length" class="skill-tags">
              <el-tag
                v-for="tech in project.tech_stack"
                :key="tech"
                size="small"
                type="info"
                effect="plain"
              >
                {{ tech }}
              </el-tag>
            </div>
            <div class="desc">{{ project.description }}</div>
          </el-card>
        </div>
        <el-empty v-else description="未提取到项目经历" :image-size="40" />

        <template v-if="parsed.summary">
          <h4 class="block-title">自我评价</h4>
          <p class="desc">{{ parsed.summary }}</p>
        </template>
      </template>
    </el-card>

    <!-- 匹配报告 -->
    <el-card shadow="never" class="app-card section">
      <template #header>
        <div class="card-header">
          <span class="card-title">岗位匹配报告</span>
          <el-button
            v-if="detail?.status === 'done' && detail.match_status !== 'running'"
            type="primary"
            size="small"
            @click="onMatch"
          >
            {{ detail.match_status === "done" ? "重新匹配" : "开始匹配" }}
          </el-button>
          <el-tag v-else-if="detail?.match_status === 'running'" type="warning" size="small">
            匹配中...
          </el-tag>
        </div>
      </template>

      <el-empty
        v-if="!matches.length && detail?.match_status !== 'running'"
        description="尚未匹配，点击右上角「开始匹配」"
      />
      <div v-for="match in matches" :key="match.id">
        <MatchCard :match="match" />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { Hide, View } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";
import { computed, onMounted, onUnmounted, ref } from "vue";
import { useRoute } from "vue-router";

import * as resumeApi from "@/api/resume";
import MatchCard from "@/components/MatchCard.vue";
import type { MatchOut } from "@/types/match";
import type { ResumeDetailOut, RevealedContact } from "@/types/resume";

const route = useRoute();
const resumeId = Number(route.params.id);

const detail = ref<ResumeDetailOut | null>(null);
const matches = ref<MatchOut[]>([]);
const revealed = ref<RevealedContact | null>(null);
const loading = ref(false);
let pollTimer: number | undefined;

const parsed = computed(() => detail.value?.parsed ?? null);

/** Toggle between masked (default) and revealed PII values. */
async function toggleReveal() {
  if (revealed.value) {
    revealed.value = null;
    return;
  }
  revealed.value = await resumeApi.revealContact(resumeId);
}

function period(start: string, end: string): string {
  return `${start || "?"} ~ ${end || "至今"}`;
}

async function load() {
  loading.value = true;
  try {
    detail.value = await resumeApi.getResume(resumeId);
    if (detail.value.match_status !== "idle") {
      matches.value = await resumeApi.listMatches(resumeId);
    }
    ensurePolling();
  } finally {
    loading.value = false;
  }
}

/** Poll while parsing or matching is in flight. */
function ensurePolling() {
  const busy =
    detail.value?.status === "processing" || detail.value?.match_status === "running";
  if (busy && pollTimer === undefined) {
    pollTimer = window.setInterval(load, 2000);
  } else if (!busy && pollTimer !== undefined) {
    window.clearInterval(pollTimer);
    pollTimer = undefined;
  }
}

async function onMatch() {
  await resumeApi.startMatch(resumeId);
  ElMessage.success("匹配任务已启动");
  await load();
}

onMounted(load);
onUnmounted(() => {
  if (pollTimer !== undefined) window.clearInterval(pollTimer);
});
</script>

<style scoped>
.page-header {
  margin-bottom: 16px;
}
.section {
  margin-bottom: 16px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.profile-head {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 16px;
  padding: 4px 0;
}
.avatar {
  width: 52px;
  height: 52px;
  border-radius: 16px;
  background: var(--brand-gradient);
  color: #fff;
  font-size: 22px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 6px 16px rgba(124, 58, 237, 0.35);
  flex-shrink: 0;
}
.profile-name {
  font-size: 18px;
  font-weight: 700;
  color: #1e293b;
}
.profile-sub {
  font-size: 13px;
  color: #94a3b8;
  margin-top: 3px;
}
.basic {
  margin-bottom: 8px;
}
.contact {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
.block-title {
  margin: 18px 0 8px;
  font-size: 14px;
  font-weight: 600;
  color: #334155;
  display: flex;
  align-items: center;
  gap: 6px;
}
.block-title::before {
  content: "";
  width: 3px;
  height: 12px;
  border-radius: 2px;
  background: var(--brand-gradient);
}
.skill-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.desc {
  color: #606266;
  font-size: 13px;
  line-height: 1.6;
  margin-top: 4px;
  white-space: pre-line;
}
.project-list {
  display: grid;
  gap: 10px;
}
.project {
  border: 1px solid #ebeef5;
}
.project-head {
  display: flex;
  align-items: center;
  gap: 10px;
}
.role {
  color: #909399;
  font-size: 13px;
}
</style>
