import http from "./http";
import type { MatchOut } from "@/types/match";
import type { ResumeDetailOut, ResumeOut, RevealedContact } from "@/types/resume";

export function uploadResume(file: File): Promise<ResumeOut> {
  const form = new FormData();
  form.append("file", file);
  return http.post("/resumes/upload", form).then((r) => r.data);
}

export function listResumes(): Promise<ResumeOut[]> {
  return http.get("/resumes").then((r) => r.data);
}

export function getResume(id: number): Promise<ResumeDetailOut> {
  return http.get(`/resumes/${id}`).then((r) => r.data);
}

export function revealContact(id: number): Promise<RevealedContact> {
  return http.get(`/resumes/${id}/reveal`).then((r) => r.data);
}

export function deleteResume(id: number): Promise<void> {
  return http.delete(`/resumes/${id}`).then(() => undefined);
}

export function startMatch(id: number): Promise<{ resume_id: number; status: string }> {
  return http.post(`/resumes/${id}/match`).then((r) => r.data);
}

export function listMatches(id: number): Promise<MatchOut[]> {
  return http.get(`/resumes/${id}/matches`).then((r) => r.data);
}
