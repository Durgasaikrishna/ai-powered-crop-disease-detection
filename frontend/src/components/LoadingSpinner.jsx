import React from "react";

export default function LoadingSpinner({ title, description }) {
  return (
    <div className="loading-panel" role="status" aria-live="polite">
      <div className="leaf-spinner" />
      <h3 style={{ margin: 0, color: "var(--heading-color)" }}>{title}</h3>
      {description && (
        <p style={{ margin: 0, color: "var(--text-muted)", maxWidth: "420px" }}>
          {description}
        </p>
      )}
    </div>
  );
}
