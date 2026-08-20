<template>
  <el-card shadow="never" class="match-card" :class="{ top: match.score >= 80 }">
    <div class="match-head">
      <div class="score-wrap">
        <el-progress
          type="circle"
          :percentage="match.score"
          :width="82"
          :stroke-width="8"
          :color="scoreGradient"
        >
          <template #default>
            <div class="score-num">{{ match.score }}</div>
            <div class="score-label">匹配度</div>
          </template>
        </el-progress>
      </div>
      <div class="match-info">
        <div class="job-line">
          <span class="job-title">{{ match.job_title }}</span>
          <el-tag v-if="match.score >= 80" size="small" type="success" effect="light">
            高度匹配
          </el-tag>
        </div>
        <div class="job-meta">
          <span v-if="match.company">{{ match.company }}</span>
          <span v-if="match.location">· {{ match.location }}</span>
        </div>
        <div class="job-summary">{{ match.summary }}</div>
      </div>
    </div>
    <el-collapse>
      <el-collapse-item title="匹配详情" :name="match.id">
        <div class="detail-grid">
          <div>
            <h4 class="ok">✓ 满足要求（{{ match.matched_requirements.length }}）</h4>
            <ul>
              <li v-for="(item, i) in match.matched_requirements" :key="i">{{ item }}</li>
            </ul>
          </div>
          <div>
            <h4 class="miss">✗ 待补足（{{ match.missing_requirements.length }}）</h4>
            <ul>
              <li v-for="(item, i) in match.missing_requirements" :key="i">{{ item }}</li>
            </ul>
          </div>
          <div>
            <h4 class="tip">💡 提升建议</h4>
            <ul>
              <li v-for="(item, i) in match.suggestions" :key="i">{{ item }}</li>
            </ul>
          </div>
        </div>
      </el-collapse-item>
    </el-collapse>
  </el-card>
</template>

<script setup lang="ts">
import { computed } from "vue";

import type { MatchOut } from "@/types/match";

const props = defineProps<{ match: MatchOut }>();

// el-progress accepts a string, function, or segment array — not a plain
// object, so use a per-score-tier two-stop segment gradient.
const scoreGradient = computed(() => {
  if (props.match.score >= 80) {
    return [
      { color: "#10b981", percentage: 100 },
      { color: "#34d399", percentage: 0 },
    ];
  }
  if (props.match.score >= 60) {
    return [
      { color: "#f59e0b", percentage: 100 },
      { color: "#fbbf24", percentage: 0 },
    ];
  }
  return [
    { color: "#ef4444", percentage: 100 },
    { color: "#f87171", percentage: 0 },
  ];
});
</script>

<style scoped>
.match-card {
  margin-bottom: 14px;
  border-radius: var(--app-card-radius);
  border: 1px solid #eef0f7;
  box-shadow: var(--app-shadow-1);
  transition: box-shadow 0.25s ease, transform 0.25s ease;
}
.match-card:hover {
  box-shadow: var(--app-shadow-2);
  transform: translateY(-1px);
}
.match-card.top {
  border: 1px solid rgba(16, 185, 129, 0.35);
  background: linear-gradient(180deg, rgba(16, 185, 129, 0.04), #fff 55%);
}
.match-head {
  display: flex;
  gap: 22px;
  align-items: center;
}
.score-wrap :deep(.el-progress__text) {
  display: flex;
  flex-direction: column;
  align-items: center;
  line-height: 1.1;
}
.score-num {
  font-size: 22px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: #1e293b;
}
.score-label {
  font-size: 10px;
  color: #94a3b8;
  margin-top: 3px;
}
.match-info {
  flex: 1;
  min-width: 0;
}
.job-line {
  display: flex;
  align-items: center;
  gap: 10px;
}
.job-title {
  font-size: 16px;
  font-weight: 700;
  color: #1e293b;
}
.job-meta {
  color: #94a3b8;
  font-size: 13px;
  margin-top: 3px;
}
.job-summary {
  margin-top: 8px;
  color: #475569;
  line-height: 1.65;
  font-size: 13px;
}
.detail-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  padding: 4px 8px 8px;
}
.detail-grid h4 {
  margin: 0 0 8px;
  font-size: 14px;
}
.detail-grid ul {
  margin: 0;
  padding-left: 18px;
}
.detail-grid li {
  margin-bottom: 6px;
  font-size: 13px;
  color: #475569;
  line-height: 1.6;
}
.detail-grid .ok {
  color: #10b981;
}
.detail-grid .miss {
  color: #ef4444;
}
.detail-grid .tip {
  color: #f59e0b;
}
@media (max-width: 900px) {
  .detail-grid {
    grid-template-columns: 1fr;
  }
}
</style>
