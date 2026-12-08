import React from "react";
import { Moon, Sun } from "lucide-react";
import { useLanguage } from "../context/LanguageContext";
import { useTheme } from "../context/ThemeContext";

export default function ThemeToggle() {
  const { theme, setTheme } = useTheme();
  const { t } = useLanguage();

  return (
    <div className="theme-toggle" role="group" aria-label="Theme switcher">
      <button
        type="button"
        className={`theme-icon-btn ${theme === "light" ? "active" : ""}`}
        onClick={() => setTheme("light")}
        title={t.theme.light}
        aria-label={t.theme.light}
        aria-pressed={theme === "light"}
      >
        <Sun size={16} />
      </button>
      <button
        type="button"
        className={`theme-icon-btn ${theme === "dark" ? "active" : ""}`}
        onClick={() => setTheme("dark")}
        title={t.theme.dark}
        aria-label={t.theme.dark}
        aria-pressed={theme === "dark"}
      >
        <Moon size={16} />
      </button>
    </div>
  );
}
