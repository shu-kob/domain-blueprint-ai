import { Handle, Position, NodeProps } from "reactflow";

interface UmlNodeData {
  node_type: string;
  node_name: string;
  properties: Record<string, unknown>;
}

const STEREOTYPE: Record<string, string> = {
  actor: "«actor»",
  usecase: "«usecase»",
  entity: "«entity»",
  value_object: "«value object»",
  aggregate_root: "«aggregate root»",
  domain_service: "«service»",
  lifeline: "«lifeline»",
};

export function UmlNodeView({ data }: NodeProps<UmlNodeData>) {
  const attrs = (data.properties?.attributes as unknown[]) ?? [];
  const methods = (data.properties?.methods as unknown[]) ?? [];
  const className = data.properties?.class_name as string | undefined;
  const showMembers =
    data.node_type === "entity" ||
    data.node_type === "aggregate_root" ||
    data.node_type === "value_object" ||
    data.node_type === "domain_service";

  return (
    <div className={`uml-node ${data.node_type}`}>
      <Handle type="target" position={Position.Left} />
      <span className="stereotype">{STEREOTYPE[data.node_type] ?? `«${data.node_type}»`}</span>
      <div className="title">{data.node_name}</div>
      {className && data.node_type === "lifeline" && (
        <div style={{ color: "#94a0b8", fontSize: 11 }}>: {className}</div>
      )}
      {showMembers && (attrs.length > 0 || methods.length > 0) && (
        <div className="members">
          {attrs.map((a, i) => (
            <div key={`a${i}`} className="row">
              - {renderMember(a)}
            </div>
          ))}
          {methods.map((m, i) => (
            <div key={`m${i}`} className="row">
              + {renderMember(m, true)}
            </div>
          ))}
        </div>
      )}
      <Handle type="source" position={Position.Right} />
    </div>
  );
}

function renderMember(value: unknown, isMethod = false): string {
  if (typeof value === "string") return isMethod ? `${value}()` : value;
  if (value && typeof value === "object") {
    const v = value as Record<string, unknown>;
    const name = String(v.name ?? "?");
    const type = v.type ? `: ${v.type}` : "";
    return isMethod ? `${name}()${type}` : `${name}${type}`;
  }
  return String(value);
}
