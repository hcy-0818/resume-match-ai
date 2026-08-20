export interface Job {
  id: number;
  title: string;
  company: string | null;
  department: string | null;
  location: string | null;
  description: string;
  requirements: string | null;
  created_at: string;
}

export interface JobCreate {
  title: string;
  company?: string;
  department?: string;
  location?: string;
  description: string;
  requirements?: string;
}

export interface JobImportResult {
  imported: number;
  failed: number;
  errors: string[];
}
