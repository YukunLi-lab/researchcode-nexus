/**
 * ResearchCode Nexus — API Client
 *
 * Typed fetch wrapper for the FastAPI backend.
 * Handles auth, error parsing, and response normalization.
 */

import type {
  PipelineRead,
  PipelineDetailRead,
  PipelineListRead,
  PipelineRunRead,
  AgentNodeRead,
  ArtifactRead,
  ArtifactListRead,
  ResearchPromptResponse,
  PaginatedResponse,
  CreatedResponse,
  UpdatedResponse,
  DeletedResponse,
  SuccessResponse,
} from "@/types/api";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const API_PREFIX = "/api/v1";

// =============================================================================
// Fetch wrapper
// =============================================================================

class ApiError extends Error {
  constructor(
    public readonly code: string,
    message: string,
    public readonly status: number,
    public readonly detail?: unknown,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function apiFetch<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const token = typeof window !== "undefined" ? localStorage.getItem("rcn_token") : null;

  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const response = await fetch(`${BASE_URL}${API_PREFIX}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let errorData;
    try {
      errorData = await response.json();
    } catch {
      errorData = {};
    }
    throw new ApiError(
      errorData?.error?.code || `HTTP_${response.status}`,
      errorData?.error?.message || `Request failed: ${response.statusText}`,
      response.status,
      errorData?.error?.detail,
    );
  }

  // Handle 204 No Content
  if (response.status === 204) {
    return {} as T;
  }

  return response.json();
}

// =============================================================================
// Pipelines
// =============================================================================

export const pipelinesApi = {
  list(params?: {
    page?: number;
    page_size?: number;
    status?: string;
    search?: string;
  }): Promise<PaginatedResponse<PipelineRead>> {
    const qs = new URLSearchParams();
    if (params?.page) qs.set("page", String(params.page));
    if (params?.page_size) qs.set("page_size", String(params.page_size));
    if (params?.status) qs.set("status", params.status);
    if (params?.search) qs.set("search", params.search);
    const query = qs.toString() ? `?${qs.toString()}` : "";
    return apiFetch<PaginatedResponse<PipelineRead>>(`/pipelines${query}`);
  },

  get(id: string): Promise<PipelineDetailRead> {
    return apiFetch<PipelineDetailRead>(`/pipelines/${id}`);
  },

  create(data: {
    name: string;
    description?: string;
    template_id?: string;
    graph_definition?: object;
  }): Promise<CreatedResponse<PipelineRead>> {
    return apiFetch<CreatedResponse<PipelineRead>>("/pipelines", {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  update(
    id: string,
    data: Partial<{
      name: string;
      description: string;
      status: string;
      graph_definition: object;
      settings: object;
    }>,
  ): Promise<UpdatedResponse<PipelineRead>> {
    return apiFetch<UpdatedResponse<PipelineRead>>(`/pipelines/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    });
  },

  delete(id: string): Promise<DeletedResponse> {
    return apiFetch<DeletedResponse>(`/pipelines/${id}`, {
      method: "DELETE",
    });
  },

  // Nodes
  createNode(
    pipelineId: string,
    data: {
      node_type: string;
      label: string;
      position_x?: number;
      position_y?: number;
      config?: object;
      input_ports?: object[];
      output_ports?: object[];
      condition?: string;
    },
  ): Promise<CreatedResponse<AgentNodeRead>> {
    return apiFetch<CreatedResponse<AgentNodeRead>>(`/pipelines/${pipelineId}/nodes`, {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  updateNode(
    pipelineId: string,
    nodeId: string,
    data: Partial<AgentNodeRead>,
  ): Promise<UpdatedResponse<AgentNodeRead>> {
    return apiFetch<UpdatedResponse<AgentNodeRead>>(
      `/pipelines/${pipelineId}/nodes/${nodeId}`,
      { method: "PATCH", body: JSON.stringify(data) },
    );
  },

  deleteNode(pipelineId: string, nodeId: string): Promise<DeletedResponse> {
    return apiFetch<DeletedResponse>(`/pipelines/${pipelineId}/nodes/${nodeId}`, {
      method: "DELETE",
    });
  },

  // Runs
  createRun(
    pipelineId: string,
    data: { prompt: string; settings?: object },
  ): Promise<CreatedResponse<PipelineRunRead>> {
    return apiFetch<CreatedResponse<PipelineRunRead>>(`/pipelines/${pipelineId}/runs`, {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  listRuns(
    pipelineId: string,
    params?: { page?: number; page_size?: number },
  ): Promise<PaginatedResponse<PipelineRunRead>> {
    const qs = new URLSearchParams();
    if (params?.page) qs.set("page", String(params.page));
    if (params?.page_size) qs.set("page_size", String(params.page_size));
    const query = qs.toString() ? `?${qs.toString()}` : "";
    return apiFetch<PaginatedResponse<PipelineRunRead>>(
      `/pipelines/${pipelineId}/runs${query}`,
    );
  },

  getRun(pipelineId: string, runId: string): Promise<PipelineRunRead> {
    return apiFetch<PipelineRunRead>(`/pipelines/${pipelineId}/runs/${runId}`);
  },
};

// =============================================================================
// Artifacts
// =============================================================================

export const artifactsApi = {
  list(params?: {
    page?: number;
    page_size?: number;
    type?: string;
    run_id?: string;
    name?: string;
  }): Promise<PaginatedResponse<ArtifactRead>> {
    const qs = new URLSearchParams();
    if (params?.page) qs.set("page", String(params.page));
    if (params?.page_size) qs.set("page_size", String(params.page_size));
    if (params?.type) qs.set("type", params.type);
    if (params?.run_id) qs.set("run_id", params.run_id);
    if (params?.name) qs.set("name", params.name);
    const query = qs.toString() ? `?${qs.toString()}` : "";
    return apiFetch<PaginatedResponse<ArtifactRead>>(`/artifacts${query}`);
  },

  get(id: string): Promise<ArtifactRead> {
    return apiFetch<ArtifactRead>(`/artifacts/${id}`);
  },

  create(data: {
    name: string;
    artifact_type: string;
    description?: string;
    run_id?: string;
    tags?: string[];
    metadata?: object;
  }): Promise<CreatedResponse<ArtifactRead>> {
    return apiFetch<CreatedResponse<ArtifactRead>>("/artifacts", {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  delete(id: string): Promise<DeletedResponse> {
    return apiFetch<DeletedResponse>(`/artifacts/${id}`, { method: "DELETE" });
  },
};

// =============================================================================
// Agents
// =============================================================================

export const agentsApi = {
  parsePrompt(data: {
    prompt: string;
    generate_pipeline?: boolean;
  }): Promise<ResearchPromptResponse> {
    return apiFetch<ResearchPromptResponse>("/agents/parse-prompt", {
      method: "POST",
      body: JSON.stringify(data),
    });
  },
};

// =============================================================================
// Health
// =============================================================================

export const healthApi = {
  check(): Promise<{ status: string; version: string; uptime_seconds: number }> {
    return apiFetch<{ status: string; version: string; uptime_seconds: number }>("/health");
  },
};

export { ApiError };
