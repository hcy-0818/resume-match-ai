// API types mirror backend/app/schemas — keep in sync on backend changes.

export interface Education {
  school: string;
  degree: string;
  major: string;
  start_date: string;
  end_date: string;
}

export interface WorkExperience {
  company: string;
  position: string;
  start_date: string;
  end_date: string;
  description: string;
}

export interface Project {
  name: string;
  role: string;
  tech_stack: string[];
  description: string;
}

export interface ResumeInfo {
  name: string;
  phone: string;
  email: string;
  city: string;
  years_of_experience: number | null;
  education: Education[];
  work_experience: WorkExperience[];
  projects: Project[];
  skills: string[];
  summary: string;
}

export type ResumeStatus = "processing" | "done" | "failed";
export type MatchStatus = "idle" | "running" | "done" | "failed";

export interface ResumeOut {
  id: number;
  filename: string;
  file_type: string;
  status: ResumeStatus;
  error_message: string | null;
  match_status: MatchStatus;
  created_at: string;
}

export interface ResumeDetailOut extends ResumeOut {
  parsed: ResumeInfo | null;
  raw_text: string | null;
}

/** Full PII values from the explicit reveal endpoint. */
export interface RevealedContact {
  name: string;
  phone: string;
  email: string;
}
