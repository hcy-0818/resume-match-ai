import http from "./http";
import type { Job, JobCreate, JobImportResult } from "@/types/job";

export function listJobs(): Promise<Job[]> {
  return http.get("/jobs").then((r) => r.data);
}

export function getJob(id: number): Promise<Job> {
  return http.get(`/jobs/${id}`).then((r) => r.data);
}

export function createJob(payload: JobCreate): Promise<Job> {
  return http.post("/jobs", payload).then((r) => r.data);
}

export function updateJob(id: number, payload: Partial<JobCreate>): Promise<Job> {
  return http.put(`/jobs/${id}`, payload).then((r) => r.data);
}

export function deleteJob(id: number): Promise<void> {
  return http.delete(`/jobs/${id}`).then(() => undefined);
}

export function importJobs(file: File): Promise<JobImportResult> {
  const form = new FormData();
  form.append("file", file);
  return http.post("/jobs/import", form).then((r) => r.data);
}
