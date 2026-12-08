import React from "react";
import { Link } from "react-router-dom";
import { useLanguage } from "../context/LanguageContext";
import BrandLogo from "./BrandLogo";

export default function Footer() {
  const { language, t } = useLanguage();
  const productsLabel = language === "te" ? "ఉత్పత్తులు" : "Products";

  return (
    <footer className="footer">
      <div className="footer-inner">
        <div className="footer-brand">
          <BrandLogo variant="full" showTagline onDark size={38} />
          <p style={{ margin: "10px 0 0", opacity: 0.9, maxWidth: "460px" }}>
            {t.footer.text}
          </p>
        </div>

        <div className="footer-links">
          <strong style={{ display: "block", marginBottom: "8px" }}>
            {t.footer.linksTitle || "Quick Links"}
          </strong>
          <div className="footer-link-list">
            <Link to="/home">{t.nav.home}</Link>
            <Link to="/detect">{t.nav.detect}</Link>
            <Link to="/advisory">{t.nav.advisory}</Link>
            <Link to="/products">{productsLabel}</Link>
            <Link to="/history">{t.nav.history}</Link>
          </div>
        </div>
      </div>
    </footer>
  );
}
