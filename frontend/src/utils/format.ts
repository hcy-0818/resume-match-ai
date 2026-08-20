/** Format an ISO datetime string for display. */
export function formatDate(iso: string | null | undefined): string {
  if (!iso) return "-";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  const pad = (n: number) => String(n).padStart(2, "0");
  return (
    `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ` +
    `${pad(date.getHours())}:${pad(date.getMinutes())}`
  );
}

/** Element Plus tag type for a match score. */
export function scoreType(score: number): "success" | "warning" | "danger" {
  if (score >= 80) return "success";
  if (score >= 60) return "warning";
  return "danger";
}

/** Label map for resume/match status values. */
export function statusLabel(status: string): string {
  const labels: Record<string, string> = {
    processing: "解析中",
    done: "已完成",
    failed: "失败",
    idle: "未匹配",
    running: "匹配中",
  };
  return labels[status] ?? status;
}
