import React from "react";

export default function AgriculturalIllustration() {
  return (
    <svg
      viewBox="0 0 360 280"
      width="100%"
      height="auto"
      role="img"
      aria-label="Illustration of crop leaf health scan"
      style={{ maxWidth: "330px", display: "block", margin: "0 auto" }}
    >
      <defs>
        <linearGradient id="leafGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#22c55e" />
          <stop offset="100%" stopColor="#15803d" />
        </linearGradient>
      </defs>
      <circle cx="180" cy="140" r="118" fill="#dcfce7" />
      <circle cx="180" cy="140" r="92" fill="#ffffff" stroke="#86efac" strokeWidth="3" />
      {/* Sun */}
      <circle cx="268" cy="54" r="20" fill="#fde047" />
      {/* Leaf shape */}
      <path
        d="M115 190 C110 120, 175 72, 245 86 C235 162, 185 206, 115 190 Z"
        fill="url(#leafGrad)"
      />
      {/* Leaf stem & central vein */}
      <path
        d="M100 206 Q155 150 228 98"
        stroke="#f0fdf4"
        strokeWidth="5"
        strokeLinecap="round"
        fill="none"
      />
      <path
        d="M148 164 L142 132 M176 142 L172 114 M160 156 L194 156"
        stroke="#bbf7d0"
        strokeWidth="3.5"
        strokeLinecap="round"
      />
      {/* Scan frame corners */}
      <path
        d="M84 96 L84 72 L108 72 M252 72 L276 72 L276 96 M84 184 L84 208 L108 208 M252 208 L276 208 L276 184"
        stroke="#166534"
        strokeWidth="5"
        strokeLinecap="round"
        fill="none"
      />
    </svg>
  );
}
