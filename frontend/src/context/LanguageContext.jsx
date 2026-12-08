import React, { createContext, useContext, useEffect, useState } from "react";
import { LANGUAGES, translations } from "../i18n/translations";

const LanguageContext = createContext(null);
const VALID_CODES = new Set(LANGUAGES.map((l) => l.code));

export function LanguageProvider({ children }) {
  const [language, setLanguage] = useState(() => {
    const saved = localStorage.getItem("kisanleaf_lang");
    return saved && VALID_CODES.has(saved) ? saved : "en";
  });

  const changeLanguage = (lang) => {
    const next = VALID_CODES.has(lang) ? lang : "en";
    setLanguage(next);
    localStorage.setItem("kisanleaf_lang", next);
  };

  useEffect(() => {
    const meta = LANGUAGES.find((l) => l.code === language) || LANGUAGES[0];
    document.documentElement.lang = meta.code;
    document.documentElement.dir = meta.dir;
  }, [language]);

  const t = translations[language] || translations.en;

  return (
    <LanguageContext.Provider
      value={{ language, setLanguage: changeLanguage, t, languages: LANGUAGES }}
    >
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const ctx = useContext(LanguageContext);
  if (!ctx) {
    throw new Error("useLanguage must be used inside LanguageProvider");
  }
  return ctx;
}
