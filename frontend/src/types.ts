export type DiagramType = "usecase" | "class" | "sequence";

export interface UmlNode {
  node_id: string;
  node_type: string;
  node_name: string;
  properties: Record<string, unknown>;
  x: number;
  y: number;
}

export interface UmlEdge {
  edge_id: string;
  source_node_id: string;
  target_node_id: string;
  relation_type: string;
  label: string | null;
}

export interface Diagram {
  diagram_id: string;
  project_id: string;
  diagram_name: string;
  diagram_type: DiagramType;
  nodes: UmlNode[];
  edges: UmlEdge[];
}

export interface DiagramSummary {
  diagram_id: string;
  diagram_name: string;
  diagram_type: DiagramType;
}

export interface ProjectSummary {
  project_id: string;
  diagrams: DiagramSummary[];
}

export type ModelName =
  | "gemini-3-flash"
  | "gemini-3.1-pro"
  | "claude-sonnet-4.6"
  | "claude-opus-4.7";

export interface ChatMessage {
  role: "user" | "assistant" | "system";
  content: string;
}

export interface Operation {
  op:
    | "add_node"
    | "update_node"
    | "delete_node"
    | "add_edge"
    | "update_edge"
    | "delete_edge";
  node?: UmlNode & { node_id: string };
  edge?: UmlEdge;
  node_id?: string;
  edge_id?: string;
}

export interface ChatResponse {
  reply: string;
  operations: Operation[];
  model: ModelName;
}

export interface AnalysisIssue {
  code: string;
  severity: "error" | "warning" | "info";
  message: string;
  diagram_id?: string;
  node_id?: string;
  edge_id?: string;
}

export interface AnalysisReport {
  ok: boolean;
  issues: AnalysisIssue[];
}
