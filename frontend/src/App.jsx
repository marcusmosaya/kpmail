const { useState, useEffect, useCallback } = React;

const API_BASE = "http://localhost:8000/api";

function apiFetch(url, options = {}) {
  const token = localStorage.getItem("access_token");
  const headers = { "Content-Type": "application/json", ...options.headers };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  return fetch(`${API_BASE}${url}`, { ...options, headers }).then(r => {
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return r.json();
  });
}

function useToast() {
  const [toast, setToast] = useState(null);
  const show = useCallback((msg, type = "success") => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3000);
  }, []);
  return [toast, show];
}

function Spinner() {
  return React.createElement("div", { className: "spinner" });
}

function Button({ children, onClick, variant = "primary", disabled, ...props }) {
  const cls = variant === "secondary" ? "btn btn-secondary" : "btn";
  return React.createElement("button", { className: cls, onClick, disabled, ...props }, children);
}

function Input({ label, name, value, onChange, type = "text", placeholder, error }) {
  return React.createElement("div", { className: "form-group" },
    label && React.createElement("label", { className: "label", htmlFor: name }, label),
    React.createElement("input", { className: `input ${error ? "input-error" : ""}`, type, name, value, onChange, placeholder }),
    error && React.createElement("div", { className: "error" }, error)
  );
}

function EmailList({ emails, onSelect }) {
  if (!emails.length) {
    return React.createElement("div", { className: "card", style: { color: "#666" } }, "No emails in this mailbox.");
  }
  return React.createElement("div", {},
    emails.map(email =>
      React.createElement("div", { key: email.id, className: `email-item ${!email.flags?.includes("\\Seen") ? "unread" : ""}`, onClick: () => onSelect(email) },
        React.createElement("div", { className: "email-subject" }, email.subject || "(no subject)"),
        React.createElement("div", { className: "email-date" }, new Date(email.received_at).toLocaleDateString())
      )
    )
  );
}

function ComposeForm({ onSubmit, onCancel }) {
  const [to, setTo] = useState("");
  const [cc, setCc] = useState("");
  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      await apiFetch("/messages/send", {
        method: "POST",
        body: JSON.stringify({
          to: to.split(",").map(s => s.trim()).filter(Boolean),
          cc: cc.split(",").map(s => s.trim()).filter(Boolean),
          subject,
          body,
        }),
      });
      onSubmit();
    } catch (err) {
      setError("Failed to send email");
    } finally {
      setLoading(false);
    }
  };

  return React.createElement("form", { onSubmit: handleSubmit, className: "card" },
    React.createElement("h3", {}, "New Email"),
    React.createElement(Input, { label: "To", name: "to", value: to, onChange: e => setTo(e.target.value), placeholder: "recipient@example.com" }),
    React.createElement(Input, { label: "CC", name: "cc", value: cc, onChange: e => setCc(e.target.value), placeholder: "cc@example.com" }),
    React.createElement(Input, { label: "Subject", name: "subject", value: subject, onChange: e => setSubject(e.target.value) }),
    React.createElement("div", { className: "form-group" },
      React.createElement("label", { className: "label" }, "Body"),
      React.createElement("textarea", { className: "input", rows: 8, value: body, onChange: e => setBody(e.target.value) })
    ),
    error && React.createElement("div", { className: "error" }, error),
    React.createElement("div", { style: { display: "flex", gap: 8 } },
      React.createElement(Button, { type: "submit", disabled: loading }, loading ? "Sending..." : "Send"),
      React.createElement(Button, { type: "button", variant: "secondary", onClick: onCancel }, "Cancel")
    )
  );
}

function LoginForm({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const data = await apiFetch("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      localStorage.setItem("access_token", data.access_token);
      localStorage.setItem("refresh_token", data.refresh_token);
      onLogin();
    } catch (err) {
      setError("Login failed");
    } finally {
      setLoading(false);
    }
  };

  return React.createElement("form", { onSubmit: handleSubmit, className: "card", style: { maxWidth: 400, margin: "40px auto" } },
    React.createElement("h2", { style: { textAlign: "center", marginBottom: 20 } }, "KPMail Login"),
    React.createElement(Input, { label: "Email", name: "email", type: "email", value: email, onChange: e => setEmail(e.target.value), placeholder: "user@example.com" }),
    React.createElement(Input, { label: "Password", name: "password", type: "password", value: password, onChange: e => setPassword(e.target.value) }),
    error && React.createElement("div", { className: "error" }, error),
    React.createElement(Button, { type: "submit", disabled: loading, style: { width: "100%" } }, loading ? "Logging in..." : "Login")
  );
}

function App() {
  const [token, setToken] = useState(localStorage.getItem("access_token"));
  const [emails, setEmails] = useState([]);
  const [selectedEmail, setSelectedEmail] = useState(null);
  const [view, setView] = useState("inbox");
  const [showCompose, setShowCompose] = useState(false);
  const [toast, showToast] = useToast();

  const loadEmails = useCallback(async () => {
    try {
      const endpoint = view === "sent" ? "/messages/sent" : "/messages/inbox";
      const data = await apiFetch(endpoint);
      setEmails(data);
    } catch (err) {
      console.error("Failed to load emails", err);
    }
  }, [view]);

  useEffect(() => {
    if (token) loadEmails();
  }, [token, loadEmails]);

  if (!token) {
    return React.createElement("div", { className: "app" },
      React.createElement("div", { style: { flex: 1, display: "flex", alignItems: "center", justifyContent: "center" } },
        React.createElement(LoginForm, { onLogin: () => setToken(localStorage.getItem("access_token")) })
      )
    );
  }

  return React.createElement("div", { className: "app" },
    React.createElement("aside", { className: "sidebar" },
      React.createElement("h1", {}, "KPMail"),
      React.createElement("nav", {},
        React.createElement("a", { href: "#inbox", onClick: () => { setView("inbox"); setSelectedEmail(null); } }, "Inbox"),
        React.createElement("a", { href: "#sent", onClick: () => { setView("sent"); setSelectedEmail(null); } }, "Sent"),
        React.createElement("a", { href: "#compose", onClick: () => { setShowCompose(true); } }, "Compose"),
        React.createElement("a", { href: "#mailboxes", onClick: () => { setView("mailboxes"); } }, "Mailboxes"),
      ),
      React.createElement("div", { style: { marginTop: "auto" } },
        React.createElement("a", { href: "#logout", onClick: () => { localStorage.clear(); setToken(null); } }, "Logout"),
      )
    ),
    React.createElement("main", { className: "main" },
      React.createElement("header", { className: "header" },
        React.createElement("h2", {}, view === "inbox" ? "Inbox" : view === "sent" ? "Sent" : view === "compose" ? "Compose" : "Mailboxes"),
        React.createElement("div", {},
          React.createElement(Button, { onClick: () => setShowCompose(true) }, "New Email")
        )
      ),
      React.createElement("div", { className: "content" },
        showCompose
          ? React.createElement(ComposeForm, { onSubmit: () => { setShowCompose(false); setView("sent"); }, onCancel: () => setShowCompose(false) })
          : selectedEmail
            ? React.createElement("div", { className: "card" },
                React.createElement("h3", {}, selectedEmail.subject || "(no subject)"),
                React.createElement("p", { style: { color: "#666", marginBottom: 8 } }, `From: ${selectedEmail.sender_id || "Unknown"}`),
                React.createElement("p", {}, selectedEmail.body || ""),
                React.createElement(Button, { variant: "secondary", onClick: () => setSelectedEmail(null) }, "Back to List")
              )
            : React.createElement(EmailList, { emails, onSelect: setSelectedEmail })
      )
    ),
    toast && React.createElement("div", { className: `toast toast-${toast.type}` }, toast.msg)
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(React.createElement(App));
