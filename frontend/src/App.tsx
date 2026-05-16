import { useEffect, useMemo, useState } from "react";
import type { Node } from "reactflow";

import { api } from "./api/client";
import { Canvas } from "./components/Canvas";
import { Chat } from "./components/Chat";
import { CodePanel } from "./components/CodePanel";
import type {
  Diagram,
  DiagramSummary,
  DiagramType,
  ProjectSummary,
} from "./types";

const DIAGRAM_TYPES: { id: DiagramType; label: string }[] = [
  { id: "usecase", label: "ユースケース図" },
  { id: "class", label: "クラス図 (DDD)" },
  { id: "sequence", label: "シーケンス図" },
];

type SidebarTab = "chat" | "code";

export default function App() {
  const [projects, setProjects] = useState<ProjectSummary[]>([]);
  const [project, setProject] = useState<ProjectSummary | null>(null);
  const [diagramType, setDiagramType] = useState<DiagramType>("class");
  const [diagram, setDiagram] = useState<Diagram | null>(null);
  const [nodes, setNodes] = useState<Node[]>([]);
  const [sidebarTab, setSidebarTab] = useState<SidebarTab>("chat");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    (async () => {
      try {
        const list = await api.listProjects();
        setProjects(list);
        if (list.length > 0) setProject(list[0]);
      } catch (err) {
        setError((err as Error).message);
      }
    })();
  }, []);

  const visibleDiagram: DiagramSummary | undefined = useMemo(() => {
    if (!project) return undefined;
    return project.diagrams.find((d) => d.diagram_type === diagramType);
  }, [project, diagramType]);

  useEffect(() => {
    if (!visibleDiagram) {
      setDiagram(null);
      return;
    }
    (async () => {
      try {
        const d = await api.getDiagram(visibleDiagram.diagram_id);
        setDiagram(d);
      } catch (err) {
        setError((err as Error).message);
      }
    })();
  }, [visibleDiagram]);

  return (
    <div className="app">
      <div className="canvas-pane">
        <div className="tab-bar">
          <div className="tabs">
            {DIAGRAM_TYPES.map((t) => (
              <button
                key={t.id}
                className={`tab ${t.id === diagramType ? "active" : ""}`}
                onClick={() => setDiagramType(t.id)}
              >
                {t.label}
              </button>
            ))}
          </div>
          <div className="toolbar">
            <select
              value={project?.project_id ?? ""}
              onChange={(e) => {
                const next = projects.find((p) => p.project_id === e.target.value);
                if (next) setProject(next);
              }}
            >
              {projects.map((p) => (
                <option key={p.project_id} value={p.project_id}>
                  {p.project_id}
                </option>
              ))}
            </select>
          </div>
        </div>
        <div className="canvas-host">
          {diagram ? (
            <Canvas
              diagram={diagram}
              onDiagramUpdate={setDiagram}
              nodes={nodes}
              setNodes={setNodes}
            />
          ) : (
            <div style={{ padding: 24, color: "#94a0b8" }}>
              {error ?? "図面を選択してください..."}
            </div>
          )}
        </div>
      </div>

      <aside className="sidebar">
        <div className="sidebar-tabs">
          <button
            className={sidebarTab === "chat" ? "active" : ""}
            onClick={() => setSidebarTab("chat")}
          >
            AIチャット
          </button>
          <button
            className={sidebarTab === "code" ? "active" : ""}
            onClick={() => setSidebarTab("code")}
          >
            コード出力
          </button>
        </div>
        {diagram ? (
          sidebarTab === "chat" ? (
            <Chat diagram={diagram} onDiagramUpdate={setDiagram} />
          ) : (
            <CodePanel diagram={diagram} />
          )
        ) : (
          <div className="sidebar-body">図面を選択するとここに表示されます。</div>
        )}
      </aside>
    </div>
  );
}
