import { useState } from "react";
import { api } from "../api/client";
import type { ChatMessage, Diagram, ModelName } from "../types";

const MODELS: ModelName[] = [
  "gemini-3-flash",
  "gemini-3.1-pro",
  "claude-sonnet-4.6",
  "claude-opus-4.7",
];

interface Props {
  diagram: Diagram;
  onDiagramUpdate: (d: Diagram) => void;
}

export function Chat({ diagram, onDiagramUpdate }: Props) {
  const [model, setModel] = useState<ModelName>("claude-sonnet-4.6");
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: "system",
      content:
        "プロンプト例: 「アクター 顧客 を追加」「集約 Order を追加」「顧客 から Order へ association」",
    },
  ]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    if (!input.trim() || busy) return;
    const nextMessages: ChatMessage[] = [
      ...messages,
      { role: "user", content: input },
    ];
    setMessages(nextMessages);
    setInput("");
    setBusy(true);
    try {
      const reply = await api.chat(diagram.diagram_id, model, nextMessages);
      setMessages((m) => [...m, { role: "assistant", content: reply.reply }]);
      if (reply.operations.length > 0) {
        const result = await api.applyOperations(diagram.diagram_id, reply.operations);
        onDiagramUpdate(result.diagram);
        setMessages((m) => [
          ...m,
          {
            role: "system",
            content: `${result.applied} 件の操作を適用しました。`,
          },
        ]);
      }
    } catch (err) {
      setMessages((m) => [
        ...m,
        { role: "system", content: `エラー: ${(err as Error).message}` },
      ]);
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <div className="sidebar-body chat-log">
        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.role}`}>
            {m.content}
          </div>
        ))}
      </div>
      <div className="composer">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="自然言語で UML を指示..."
          onKeyDown={(e) => {
            if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
              e.preventDefault();
              submit();
            }
          }}
        />
        <div className="composer-row">
          <select value={model} onChange={(e) => setModel(e.target.value as ModelName)}>
            {MODELS.map((m) => (
              <option key={m} value={m}>
                {m}
              </option>
            ))}
          </select>
          <button className="primary" disabled={busy || !input.trim()} onClick={submit}>
            {busy ? "送信中..." : "送信 (⌘/Ctrl+Enter)"}
          </button>
        </div>
      </div>
    </>
  );
}
