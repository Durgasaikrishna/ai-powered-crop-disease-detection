import React from "react";

export default function EmptyStateIllustration({ title, description, action }) {
  return (
    <div className="empty-state card">
      <svg
        viewBox="0 0 220 160"
        width="180"
        height="130"
        role="img"
        aria-label="No records illustration"
      >
        <circle cx="110" cy="82" r="64" fill="var(--green-100)" />
        <rect
          x="62"
          y="42"
          width="96"
          height="78"
          rx="12"
          fill="var(--surface)"
          stroke="var(--green-600)"
          strokeWidth="3"
        />
        <path
          d="M84 96 C84 72, 108 58, 134 64 C130 90, 110 104, 84 96 Z"
          fill="var(--green-600)"
          opacity="0.85"
        />
        <path
          d="M80 102 Q104 82 126 68"
          stroke="#ffffff"
          strokeWidth="3"
          strokeLinecap="round"
          fill="none"
        />
      </svg>
      <h3 style={{ margin: "12px 0 6px", color: "var(--heading-color)" }}>{title}</h3>
      {description && (
        <p style={{ margin: "0 0 16px", color: "var(--text-muted)", maxWidth: "420px" }}>
          {description}
        </p>
      )}
      {action}
    </div>
  );
}
