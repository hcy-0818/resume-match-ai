export interface MatchOut {
  id: number;
  resume_id: number;
  job_id: number;
  job_title: string;
  company: string | null;
  location: string | null;
  score: number;
  summary: string;
  matched_requirements: string[];
  missing_requirements: string[];
  suggestions: string[];
  created_at: string;
}
