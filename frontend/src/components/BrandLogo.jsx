import React from "react";
import iconSvg from "../assets/logo/kisanleaf-icon.svg";
import { useTheme } from "../context/ThemeContext";

export default function BrandLogo({
  variant = "full",
  showTagline = false,
  onDark = false,
  size = 38,
}) {
  const { theme } = useTheme();
  const isDarkSurface = onDark || theme === "dark";

  return (
    <span className="brand-logo-wrap">
      <img
        src={iconSvg}
        alt="KisanLeaf AI logo"
        width={size}
        height={size}
        className="brand-logo-img"
      />
      {variant === "full" && (
        <span className="brand-logo-text">
          <span
            className="brand-logo-title"
            style={{ color: isDarkSurface ? "#f0fdf4" : "var(--heading-color)" }}
          >
            KisanLeaf{" "}
            <span style={{ color: isDarkSurface ? "#4ade80" : "var(--green-600)" }}>
              AI
            </span>
          </span>
          {showTagline && (
            <span
              className="brand-logo-tagline"
              style={{ color: isDarkSurface ? "#cde5d4" : "var(--text-muted)" }}
            >
              Smart Plant Care, Healthy Harvests
            </span>
          )}
        </span>
      )}
    </span>
  );
}
