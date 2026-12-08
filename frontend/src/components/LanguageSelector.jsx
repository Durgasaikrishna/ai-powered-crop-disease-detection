import React from "react";
import { Globe } from "lucide-react";
import { useLanguage } from "../context/LanguageContext";

export default function LanguageSelector() {
  const { language, setLanguage, languages } = useLanguage();

  return (
    <div className="lang-selector-wrap">
      <span className="lang-globe" aria-hidden="true" title="Language">
        <Globe size={16} />
      </span>
      <select
        aria-label="Select language"
        className="lang-select"
        value={language}
        onChange={(e) => setLanguage(e.target.value)}
      >
        {languages.map((lang) => (
          <option key={lang.code} value={lang.code}>
            {lang.label}
          </option>
        ))}
      </select>
    </div>
  );
}
