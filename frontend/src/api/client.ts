import type {
  AnalysisReport,
  ChatMessage,
  ChatResponse,
  Diagram,
  ModelName,
  Operation,
  ProjectSummary,
} from "../types";

async function http<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(path, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status} ${res.statusText}: ${text}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  listProjects: () => http<ProjectSummary[]>("/api/projects"),

  getDiagram: (diagramId: string) =>
    http<Diagram>(`/api/uml/diagrams/${diagramId}`),

  applyOperations: (diagramId: string, operations: Operation[]) =>
    http<{ applied: number; diagram: Diagram }>(
      `/api/uml/diagrams/${diagramId}/operations`,
      {
        method: "POST",
        body: JSON.stringify({ operations }),
      },
    ),

  moveNode: (diagramId: string, nodeId: string, x: number, y: number) =>
    http<Diagram>(
      `/api/uml/diagrams/${diagramId}/nodes/${nodeId}/position`,
      { method: "PUT", body: JSON.stringify({ x, y }) },
    ),

  chat: (
    diagramId: string,
    model: ModelName,
    messages: ChatMessage[],
  ) =>
    http<ChatResponse>("/api/uml/chat", {
      method: "POST",
      body: JSON.stringify({ diagram_id: diagramId, model, messages }),
    }),

  analyze: (projectId: string) =>
    http<AnalysisReport>(`/api/uml/projects/${projectId}/analysis`),

  generateCodeUrl: (projectId: string, force: boolean) =>
    `/api/code/generate?project_id=${encodeURIComponent(projectId)}${force ? "&force=true" : ""}`,
};
