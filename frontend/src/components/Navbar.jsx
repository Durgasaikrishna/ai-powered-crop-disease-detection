import React, { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import {
  BookOpen,
  Camera,
  History,
  Home,
  LogOut,
  Menu,
  ShoppingBag,
  User,
  X,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useLanguage } from "../context/LanguageContext";
import BrandLogo from "./BrandLogo";
import LanguageSelector from "./LanguageSelector";
import ThemeToggle from "./ThemeToggle";

export default function Navbar() {
  const { language, t } = useLanguage();
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);

  const productsLabel = language === "te" ? "ఉత్పత్తులు" : "Products";

  const handleLogout = async () => {
    setMenuOpen(false);
    await logout();
    navigate("/", { replace: true });
  };

  const closeMenu = () => setMenuOpen(false);

  return (
    <header className="navbar">
      <div className="navbar-inner">
        {/* Left: KisanLeaf AI Logo & Name */}
        <div className="navbar-left">
          <NavLink to="/home" className="brand" onClick={closeMenu}>
            <BrandLogo variant="full" size={38} />
          </NavLink>

          <button
            type="button"
            className="hamburger-btn"
            aria-label={t.nav.menu}
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen((prev) => !prev)}
          >
            {menuOpen ? <X size={22} /> : <Menu size={22} />}
          </button>
        </div>

        {/* Center: Navigation links */}
        <nav
          className={`nav-links ${menuOpen ? "open" : ""}`}
          aria-label="Primary Navigation"
        >
          <NavLink
            to="/home"
            end
            onClick={closeMenu}
            className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
          >
            <Home size={17} />
            <span>{t.nav.home}</span>
          </NavLink>
          <NavLink
            to="/detect"
            onClick={closeMenu}
            className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
          >
            <Camera size={17} />
            <span>{t.nav.detect}</span>
          </NavLink>
          <NavLink
            to="/advisory"
            onClick={closeMenu}
            className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
          >
            <BookOpen size={17} />
            <span>{t.nav.advisory}</span>
          </NavLink>
          <NavLink
            to="/products"
            onClick={closeMenu}
            className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
          >
            <ShoppingBag size={17} />
            <span>{productsLabel}</span>
          </NavLink>
          <NavLink
            to="/history"
            onClick={closeMenu}
            className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
          >
            <History size={17} />
            <span>{t.nav.history}</span>
          </NavLink>
        </nav>

        {/* Right: Language selector, Theme icons, User profile & Logout */}
        <div className={`navbar-right ${menuOpen ? "open" : ""}`}>
          <LanguageSelector />
          <ThemeToggle />

          {user && (
            <div className="user-actions">
              <span
                className="user-pill"
                title={user.email || user.phone_e164 || user.full_name}
              >
                <User size={15} />
                <span className="user-name">{user.full_name}</span>
              </span>
              <button
                type="button"
                className="logout-btn"
                onClick={handleLogout}
                title={t.nav.logout}
              >
                <LogOut size={16} />
                <span>{t.nav.logout}</span>
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
