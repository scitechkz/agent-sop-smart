// rag-frontend/src/App.js
import React, { useState, useEffect } from "react";
import "./App.css";

function App() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null); // ← new state

  // 🔄 Create a new session when component mounts
  useEffect(() => {
    const createSession = async () => {
      try {
        const res = await fetch("http://127.0.0.1:8001/api/session", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
        });
        if (!res.ok) throw new Error("Failed to create session");
        const data = await res.json();
        setSessionId(data.session_id);
        console.log("✅ Session created:", data.session_id);
      } catch (err) {
        console.error("Failed to create session:", err);
        alert("Failed to start chat session. Please reload.");
      }
    };

    createSession();
  }, []);

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim() || !sessionId) return; // guard

    const userMessage = { role: "user", text: input };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    try {
      // ✅ Send to FastAPI on :8001, include session_id
      const res = await fetch("http://127.0.0.1:8001/api/query", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          session_id: sessionId, // ← required by new backend
          query: input,
        }),
      });

      if (!res.ok) {
        throw new Error(`HTTP ${res.status}: ${await res.text()}`);
      }

      const data = await res.json();
      const agentMessage = {
        role: "agent",
        text: data.response || "No response from agent.",
      };
      setMessages((prev) => [...prev, agentMessage]);
    } catch (err) {
      console.error("Error sending message:", err);
      setMessages((prev) => [
        ...prev,
        { role: "agent", text: "⚠️ Agent error. Try again." },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const startNewSession = async () => {
    // Optional: "New Chat" button logic
    setMessages([]);
    const res = await fetch("http://127.0.0.1:8001/api/session", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
    });
    const data = await res.json();
    setSessionId(data.session_id);
  };

  return (
    <div className="chat-container">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h1>Vertex RAG Agent</h1>
        <button type="button" onClick={startNewSession} disabled={loading}>
          ➕ New Chat
        </button>
      </div>

      <div className="chat-box">
        {messages.map((msg, i) => (
          <div
            key={i}
            className={msg.role === "user" ? "user-msg" : "agent-msg"}
          >
            {msg.text}
          </div>
        ))}
        {loading && <div className="agent-msg">Thinking...</div>}
      </div>

      <form onSubmit={sendMessage} className="input-area">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask something about your corpora..."
          disabled={!sessionId || loading}
        />
        <button type="submit" disabled={!input.trim() || loading}>
          Send
        </button>
      </form>
    </div>
  );
}

export default App;