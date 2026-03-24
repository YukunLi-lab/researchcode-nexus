/**
 * ResearchCode Nexus — API Type Definitions
 * Mirror of backend Pydantic schemas for end-to-end type safety.
 */

// =============================================================================
// Common
// =============================================================================

export interface PaginationParams {
  page?: number;
  page_size?: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
  has_next: boolean;
  has_prev: boolean;
}

export interface CreatedResponse<T> {
  success: boolean;
  message: string;
  item: T;
}

export interface UpdatedResponse<T> {
  success: boolean;
  message: string;
  item: T;
}

export interface DeletedResponse {
  success: boolean;
  message: string;
}

export interface SuccessResponse {
  success: boolean;
  message: string;
  data?: Record<string, unknown>;
}

// =============================================================================
// Pipeline
// =============================================================================

export interface PipelineBase {
  name: string;
  description?: string;
  settings?: Record<string, unknown>;
}

export interface PipelineCreate extends PipelineBase {
  template_id?: string;
  graph_definition?: Record<string, unknown>;
}

export interface PipelineUpdate {
  name?: string;
  description?: string;
  status?: "draft" | "paused";
  graph_definition?: Record<string, unknown>;
  settings?: Record<string, unknown>;
}

export interface PipelineRead extends PipelineBase {
  id: string;
  status: string;
  owner_id?: string;
  template_id?: string;
  github_repo_url?: string;
  github_commit_sha?: string;
  provenance_root_id?: string;
  created_at: string;
  updated_at?: string;
}

export interface PipelineDetailRead extends PipelineRead {
  nodes: AgentNodeRead[];
  runs: PipelineRunSummary[];
}

// =============================================================================
// Agent Node
// =============================================================================

export interface AgentNodeBase {
  node_type: string;
  label: string;
  position_x?: number;
  position_y?: number;
  config?: Record<string, unknown>;
  input_ports?: Record<string, unknown>[];
  output_ports?: Record<string, unknown>[];
  condition?: string;
}

export interface AgentNodeCreate extends AgentNodeBase {
  pipeline_id: string;
}

export interface AgentNodeUpdate {
  label?: string;
  position_x?: number;
  position_y?: number;
  config?: Record<string, unknown>;
  input_ports?: Record<string, unknown>[];
  output_ports?: Record<string, unknown>[];
  condition?: string;
  status?: string;
}

export interface AgentNodeRead extends AgentNodeBase {
  id: string;
  pipeline_id: string;
  status: string;
  last_run_id?: string;
  last_output?: Record<string, unknown>;
  created_at: string;
  updated_at?: string;
}

// =============================================================================
// Pipeline Run
// =============================================================================

export interface PipelineRunCreate {
  pipeline_id: string;
  prompt: string;
  settings?: Record<string, unknown>;
}

export interface PipelineRunSummary {
  id: string;
  pipeline_id: string;
  status: string;
  started_at?: string;
  completed_at?: string;
  triggered_by?: string;
  result_summary?: Record<string, unknown>;
  metrics?: Record<string, unknown>;
}

export interface PipelineRunRead extends PipelineRunSummary {
  prompt_snapshot?: string;
  error_message?: string;
  cpu_seconds?: number;
  memory_mb_max?: number;
  node_runs: PipelineRunNodeRead[];
  artifacts: ArtifactRead[];
}

export interface PipelineRunNodeRead {
  id: string;
  run_id: string;
  node_id: string;
  status: string;
  started_at?: string;
  completed_at?: string;
  output?: Record<string, unknown>;
  error_message?: string;
  tokens_used?: number;
}

// =============================================================================
// Artifact
// =============================================================================

export interface ArtifactBase {
  name: string;
  description?: string;
  artifact_type: ArtifactType;
  tags?: string[];
  metadata?: Record<string, unknown>;
}

export interface ArtifactCreate extends ArtifactBase {
  run_id?: string;
}

export interface ArtifactUpdate {
  description?: string;
  tags?: string[];
  metadata?: Record<string, unknown>;
}

export interface ArtifactRead extends ArtifactBase {
  id: string;
  version: string;
  dvc_checksum?: string;
  storage_path?: string;
  storage_url?: string;
  size_bytes?: number;
  mime_type?: string;
  content_hash?: string;
  run_id?: string;
  created_at: string;
  updated_at?: string;
}

export type ArtifactType =
  | "model"
  | "dataset"
  | "code"
  | "results"
  | "paper"
  | "figure"
  | "checkpoint"
  | "other";

export interface ArtifactListRead {
  items: ArtifactRead[];
  total: number;
  page: number;
  page_size: number;
}

// =============================================================================
// Agents
// =============================================================================

export type AgentType =
  | "hypothesis"
  | "code_gen"
  | "simulator"
  | "analyzer"
  | "paper_writer";

export interface ResearchPrompt {
  raw_prompt: string;
  domain?: "physics" | "ai" | "quantum" | "computational" | "general";
  intent: string[];
  entities: { name: string; type: string }[];
  suggested_nodes: AgentType[];
  suggested_settings: Record<string, unknown>;
}

export interface ResearchPromptRequest {
  prompt: string;
  generate_pipeline?: boolean;
}

export interface ResearchPromptResponse {
  parsed: ResearchPrompt;
  pipeline_graph?: {
    nodes: ReactFlowNode[];
    edges: ReactFlowEdge[];
    viewport?: { x: number; y: number; zoom: number };
  };
}

// =============================================================================
// React Flow Types
// =============================================================================

export interface ReactFlowNode {
  id: string;
  type?: string;
  position: { x: number; y: number };
  data?: Record<string, unknown>;
  style?: Record<string, unknown>;
  className?: string;
  sourcePosition?: string;
  targetPosition?: string;
}

export interface ReactFlowEdge {
  id: string;
  source: string;
  target: string;
  sourceHandle?: string;
  targetHandle?: string;
  type?: string;
  animated?: boolean;
  style?: Record<string, unknown>;
  className?: string;
}
