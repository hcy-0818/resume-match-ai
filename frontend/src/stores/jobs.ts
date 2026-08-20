import { defineStore } from "pinia";
import { ref } from "vue";

import * as jobApi from "@/api/job";
import type { Job } from "@/types/job";

/** Shared job list cache used by the job management page. */
export const useJobStore = defineStore("jobs", () => {
  const jobs = ref<Job[]>([]);
  const loading = ref(false);

  async function refresh(): Promise<void> {
    loading.value = true;
    try {
      jobs.value = await jobApi.listJobs();
    } finally {
      loading.value = false;
    }
  }

  return { jobs, loading, refresh };
});
