import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { AnalysisReport, Diagram } from "../types";

interface Props {
  diagram: Diagram;
}

export function CodePanel({ diagram }: Props) {
  const [report, setReport] = useState<AnalysisReport | null>(null);
  const [busy, setBusy] = useState(false);
  const projectId = diagram.project_id;

  const run = async () => {
    setBusy(true);
    try {
      setReport(await api.analyze(projectId));
    } finally {
      setBusy(false);
    }
  };

  useEffect(() => {
    void run();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [projectId]);

  return (
    <div className="sidebar-body">
      <div className="toolbar" style={{ marginBottom: 12 }}>
        <button className="ghost" onClick={run} disabled={busy}>
          {busy ? "解析中..." : "静的解析を再実行"}
        </button>
        <a
          className="primary"
          style={{ textDecoration: "none" }}
          href={api.generateCodeUrl(projectId, false)}
          download
        >
          コード & テスト生成
        </a>
        <a
          className="ghost"
          style={{ textDecoration: "none" }}
          href={api.generateCodeUrl(projectId, true)}
          download
        >
          force=true
        </a>
      </div>

      {report && (
        <>
          <div style={{ marginBottom: 8, color: report.ok ? "#5eead4" : "#f87171" }}>
            {report.ok
              ? "✅ 静的解析オールグリーン。コード生成可能です。"
              : `❌ ${report.issues.filter((i) => i.severity === "error").length} 件のエラー。`}
          </div>
          {report.issues.map((i, idx) => (
            <div key={idx} className={`issue ${i.severity}`}>
              <div>{i.message}</div>
              <code>
                {i.code} {i.diagram_id ?? ""}
                {i.node_id ? ` / node:${i.node_id}` : ""}
                {i.edge_id ? ` / edge:${i.edge_id}` : ""}
              </code>
            </div>
          ))}
        </>
      )}
    </div>
  );
}
