import React, { useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import {
  AlertTriangle,
  ArrowLeft,
  CheckCircle2,
  Eye,
  EyeOff,
  KeyRound,
  Lock,
  Mail,
  Phone,
  ShieldCheck,
  Sprout,
  User,
} from "lucide-react";
import BrandLogo from "../components/BrandLogo";
import LanguageSelector from "../components/LanguageSelector";
import LoadingSpinner from "../components/LoadingSpinner";
import ThemeToggle from "../components/ThemeToggle";
import { useAuth } from "../context/AuthContext";
import { useLanguage } from "../context/LanguageContext";
import {
  forgotPassword,
  loginEmail,
  loginMobileStart,
  registerAccount,
  requestMobileOtp,
  resetPassword,
  verifyMobileOtp,
} from "../services/api";

const COUNTRY_CODES = [
  { code: "+91", label: "+91 (IN)" },
  { code: "+1", label: "+1 (US/CA)" },
  { code: "+44", label: "+44 (UK)" },
  { code: "+61", label: "+61 (AU)" },
  { code: "+971", label: "+971 (AE)" },
  { code: "+49", label: "+49 (DE)" },
  { code: "+33", label: "+33 (FR)" },
  { code: "+34", label: "+34 (ES)" },
  { code: "+86", label: "+86 (CN)" },
  { code: "+81", label: "+81 (JP)" },
];

export default function LoginPage() {
  const { isAuthenticated, authLoading, establishSession } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();
  const location = useLocation();

  const redirectTarget = location.state?.from || "/home";

  // View: "login" | "otp" | "signup" | "forgot" | "reset"
  const [view, setView] = useState("login");
  // Login method: "mobile" | "email"
  const [loginMethod, setLoginMethod] = useState("mobile");
  // Forgot password method: "email" | "mobile"
  const [forgotMethod, setForgotMethod] = useState("email");

  // Form states
  const [fullName, setFullName] = useState("");
  const [countryCode, setCountryCode] = useState("+91");
  const [mobileNumber, setMobileNumber] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [rememberMe, setRememberMe] = useState(true);

  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  // OTP / Reset states
  const [challengeId, setChallengeId] = useState("");
  const [otpPhone, setOtpPhone] = useState("");
  const [otpCode, setOtpCode] = useState("");
  const [devOtpHint, setDevOtpHint] = useState("");

  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [infoMsg, setInfoMsg] = useState("");

  if (authLoading) {
    return (
      <div className="login-page">
        <LoadingSpinner title={t.auth.verifyingSession} />
      </div>
    );
  }

  if (isAuthenticated) {
    return <Navigate to="/home" replace />;
  }

  const clearFeedback = () => {
    setErrorMsg("");
    setInfoMsg("");
  };

  const switchView = (nextView) => {
    clearFeedback();
    setShowPassword(false);
    setShowConfirmPassword(false);
    setOtpCode("");
    setDevOtpHint("");
    setView(nextView);
  };

  const validateEmailField = (val) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val.trim());
  const validateMobileField = (val) => {
    const digits = val.replace(/\D+/g, "");
    return digits.length >= 6 && digits.length <= 15;
  };

  const handleLoginSubmit = async (e) => {
    e.preventDefault();
    clearFeedback();

    if (loginMethod === "email") {
      if (!validateEmailField(email)) {
        setErrorMsg(t.auth.errors.missingEmail);
        return;
      }
      if (password.length < 6) {
        setErrorMsg(t.auth.errors.missingPassword);
        return;
      }

      setSubmitting(true);
      try {
        const session = await loginEmail({
          email: email.trim(),
          password,
          remember_me: rememberMe,
        });
        establishSession(session, rememberMe);
        navigate(redirectTarget, { replace: true });
      } catch (err) {
        setErrorMsg(err.message || "Login failed.");
      } finally {
        setSubmitting(false);
      }
      return;
    }

    // Mobile login -> verify password & trigger OTP challenge
    if (!validateMobileField(mobileNumber)) {
      setErrorMsg(t.auth.errors.missingMobile);
      return;
    }
    if (password.length < 6) {
      setErrorMsg(t.auth.errors.missingPassword);
      return;
    }

    setSubmitting(true);
    try {
      const res = await loginMobileStart({
        country_code: countryCode,
        mobile_number: mobileNumber.trim(),
        password,
      });
      setChallengeId(res.challenge_id);
      setOtpPhone(res.phone_e164);
      setDevOtpHint(res.dev_otp_code || "");
      setOtpCode("");
      setView("otp");
    } catch (err) {
      setErrorMsg(err.message || "Mobile login failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleOtpVerifySubmit = async (e) => {
    e.preventDefault();
    clearFeedback();

    if (!/^\d{6}$/.test(otpCode.trim())) {
      setErrorMsg(t.auth.errors.invalidOtp);
      return;
    }

    setSubmitting(true);
    try {
      const session = await verifyMobileOtp({
        challenge_id: challengeId,
        otp_code: otpCode.trim(),
        remember_me: rememberMe,
      });
      establishSession(session, rememberMe);
      navigate(redirectTarget, { replace: true });
    } catch (err) {
      setErrorMsg(err.message || "OTP verification failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleResendOtp = async () => {
    clearFeedback();
    setSubmitting(true);
    try {
      const res = await requestMobileOtp({
        country_code: countryCode,
        mobile_number: mobileNumber.trim(),
      });
      setChallengeId(res.challenge_id);
      setDevOtpHint(res.dev_otp_code || "");
      setInfoMsg(`${t.auth.otpDesc} ${res.phone_e164}`);
    } catch (err) {
      setErrorMsg(err.message || "Could not resend OTP.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleSignUpSubmit = async (e) => {
    e.preventDefault();
    clearFeedback();

    if (fullName.trim().length < 2) {
      setErrorMsg(t.auth.errors.missingName);
      return;
    }

    const hasEmail = email.trim().length > 0;
    const hasMobile = mobileNumber.trim().length > 0;

    if (!hasEmail && !hasMobile) {
      setErrorMsg(t.auth.errors.missingContact);
      return;
    }
    if (hasEmail && !validateEmailField(email)) {
      setErrorMsg(t.auth.errors.missingEmail);
      return;
    }
    if (hasMobile && !validateMobileField(mobileNumber)) {
      setErrorMsg(t.auth.errors.missingMobile);
      return;
    }
    if (password.length < 6) {
      setErrorMsg(t.auth.errors.missingPassword);
      return;
    }
    if (password !== confirmPassword) {
      setErrorMsg(t.auth.errors.passwordMismatch);
      return;
    }

    setSubmitting(true);
    try {
      const session = await registerAccount({
        full_name: fullName.trim(),
        email: hasEmail ? email.trim() : null,
        country_code: hasMobile ? countryCode : null,
        mobile_number: hasMobile ? mobileNumber.trim() : null,
        password,
        remember_me: rememberMe,
      });
      establishSession(session, rememberMe);
      navigate("/home", { replace: true });
    } catch (err) {
      setErrorMsg(err.message || "Registration failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleForgotSubmit = async (e) => {
    e.preventDefault();
    clearFeedback();

    if (forgotMethod === "email" && !validateEmailField(email)) {
      setErrorMsg(t.auth.errors.missingEmail);
      return;
    }
    if (forgotMethod === "mobile" && !validateMobileField(mobileNumber)) {
      setErrorMsg(t.auth.errors.missingMobile);
      return;
    }

    setSubmitting(true);
    try {
      const res = await forgotPassword(
        forgotMethod === "email"
          ? { email: email.trim() }
          : { country_code: countryCode, mobile_number: mobileNumber.trim() }
      );
      setChallengeId(res.challenge_id);
      setDevOtpHint(res.dev_otp_code || "");
      setOtpCode("");
      setPassword("");
      setView("reset");
    } catch (err) {
      setErrorMsg(err.message || "Could not process reset request.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleResetSubmit = async (e) => {
    e.preventDefault();
    clearFeedback();

    if (!/^\d{6}$/.test(otpCode.trim())) {
      setErrorMsg(t.auth.errors.invalidOtp);
      return;
    }
    if (password.length < 6) {
      setErrorMsg(t.auth.errors.missingPassword);
      return;
    }

    setSubmitting(true);
    try {
      const res = await resetPassword({
        challenge_id: challengeId,
        otp_code: otpCode.trim(),
        new_password: password,
      });
      setPassword("");
      setOtpCode("");
      setDevOtpHint("");
      setView("login");
      setInfoMsg(res.message);
    } catch (err) {
      setErrorMsg(err.message || "Could not reset password.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="login-page">
      {/* Top Bar on Login Page */}
      <header className="login-topbar">
        <div className="brand">
          <BrandLogo variant="full" size={38} />
        </div>

        <div className="login-topbar-controls">
          <LanguageSelector />
          <ThemeToggle />
        </div>
      </header>

      {/* Centered Login Card */}
      <main className="login-center">
        <section className="login-card" aria-label="Authentication">
          <div className="login-card-header">
            <div style={{ display: "flex", justifyContent: "center", marginBottom: "8px" }}>
              <BrandLogo variant="icon" size={54} />
            </div>
            <h1>KisanLeaf AI</h1>
            <p className="login-subtitle">Smart Plant Care, Healthy Harvests</p>
          </div>

          {errorMsg && (
            <div className="alert alert-danger" role="alert">
              <AlertTriangle size={20} />
              <span>{errorMsg}</span>
            </div>
          )}

          {infoMsg && (
            <div className="alert alert-success" role="status">
              <CheckCircle2 size={20} />
              <span>{infoMsg}</span>
            </div>
          )}

          {/* VIEW 1: LOGIN */}
          {view === "login" && (
            <>
              <div className="login-heading">
                <h2>{t.auth.welcomeTitle}</h2>
                <p>{t.auth.welcomeDesc}</p>
              </div>

              <div className="auth-method-tabs" role="tablist">
                <button
                  type="button"
                  role="tab"
                  aria-selected={loginMethod === "mobile"}
                  className={`auth-tab ${loginMethod === "mobile" ? "active" : ""}`}
                  onClick={() => {
                    clearFeedback();
                    setLoginMethod("mobile");
                  }}
                >
                  <Phone size={16} />
                  <span>{t.auth.mobileTab}</span>
                </button>
                <button
                  type="button"
                  role="tab"
                  aria-selected={loginMethod === "email"}
                  className={`auth-tab ${loginMethod === "email" ? "active" : ""}`}
                  onClick={() => {
                    clearFeedback();
                    setLoginMethod("email");
                  }}
                >
                  <Mail size={16} />
                  <span>{t.auth.emailTab}</span>
                </button>
              </div>

              <form onSubmit={handleLoginSubmit} className="auth-form" noValidate>
                {loginMethod === "mobile" ? (
                  <div className="form-group">
                    <label className="form-label" htmlFor="login-mobile">
                      {t.auth.mobileLabel}
                    </label>
                    <div className="phone-input-row">
                      <select
                        aria-label={t.auth.countryCodeLabel}
                        className="form-input country-select"
                        value={countryCode}
                        onChange={(e) => setCountryCode(e.target.value)}
                      >
                        {COUNTRY_CODES.map((c) => (
                          <option key={c.code} value={c.code}>
                            {c.label}
                          </option>
                        ))}
                      </select>
                      <input
                        id="login-mobile"
                        type="tel"
                        className="form-input"
                        placeholder={t.auth.mobilePlaceholder}
                        value={mobileNumber}
                        onChange={(e) => setMobileNumber(e.target.value)}
                        autoComplete="tel-national"
                      />
                    </div>
                  </div>
                ) : (
                  <div className="form-group">
                    <label className="form-label" htmlFor="login-email">
                      {t.auth.emailLabel}
                    </label>
                    <div className="input-with-icon">
                      <Mail size={18} className="input-icon-left" />
                      <input
                        id="login-email"
                        type="email"
                        className="form-input with-left-icon"
                        placeholder={t.auth.emailPlaceholder}
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        autoComplete="email"
                      />
                    </div>
                  </div>
                )}

                <div className="form-group">
                  <label className="form-label" htmlFor="login-password">
                    {t.auth.passwordLabel}
                  </label>
                  <div className="input-with-icon">
                    <Lock size={18} className="input-icon-left" />
                    <input
                      id="login-password"
                      type={showPassword ? "text" : "password"}
                      className="form-input with-left-icon with-right-icon"
                      placeholder={t.auth.passwordPlaceholder}
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      autoComplete="current-password"
                    />
                    <button
                      type="button"
                      className="password-eye-btn"
                      onClick={() => setShowPassword((prev) => !prev)}
                      aria-label={
                        showPassword ? t.auth.hidePassword : t.auth.showPassword
                      }
                    >
                      {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                    </button>
                  </div>
                </div>

                <div className="form-row-between">
                  <label className="checkbox-label">
                    <input
                      type="checkbox"
                      checked={rememberMe}
                      onChange={(e) => setRememberMe(e.target.checked)}
                    />
                    <span>{t.auth.rememberMe}</span>
                  </label>
                  <button
                    type="button"
                    className="link-btn"
                    onClick={() => switchView("forgot")}
                  >
                    {t.auth.forgotPassword}
                  </button>
                </div>

                <button
                  type="submit"
                  className="btn btn-primary auth-submit-btn"
                  disabled={submitting}
                >
                  {t.auth.loginBtn}
                </button>
              </form>

              <p className="auth-switch-text">
                {t.auth.noAccountPrompt}{" "}
                <button
                  type="button"
                  className="link-btn strong"
                  onClick={() => switchView("signup")}
                >
                  {t.auth.createAccountLink}
                </button>
              </p>
            </>
          )}

          {/* VIEW 2: MOBILE OTP VERIFICATION */}
          {view === "otp" && (
            <>
              <div className="login-heading">
                <h2>{t.auth.otpTitle}</h2>
                <p>
                  {t.auth.otpDesc} <strong>{otpPhone}</strong>
                </p>
              </div>

              {devOtpHint && (
                <div className="alert alert-success">
                  <ShieldCheck size={20} />
                  <span>
                    {t.auth.devOtpNotice} <strong>{devOtpHint}</strong>
                  </span>
                </div>
              )}

              <form onSubmit={handleOtpVerifySubmit} className="auth-form" noValidate>
                <div className="form-group">
                  <label className="form-label" htmlFor="otp-input">
                    {t.auth.otpLabel}
                  </label>
                  <div className="input-with-icon">
                    <KeyRound size={18} className="input-icon-left" />
                    <input
                      id="otp-input"
                      type="text"
                      inputMode="numeric"
                      maxLength={6}
                      className="form-input with-left-icon"
                      placeholder={t.auth.otpPlaceholder}
                      value={otpCode}
                      onChange={(e) => setOtpCode(e.target.value.replace(/\D+/g, ""))}
                    />
                  </div>
                </div>

                <button
                  type="submit"
                  className="btn btn-primary auth-submit-btn"
                  disabled={submitting}
                >
                  {t.auth.verifyOtpBtn}
                </button>

                <div className="form-row-between">
                  <button
                    type="button"
                    className="link-btn"
                    onClick={handleResendOtp}
                    disabled={submitting}
                  >
                    {t.auth.resendOtpBtn}
                  </button>
                  <button
                    type="button"
                    className="link-btn"
                    onClick={() => switchView("login")}
                  >
                    <ArrowLeft size={14} style={{ verticalAlign: "middle" }} />{" "}
                    {t.auth.backToLogin}
                  </button>
                </div>
              </form>
            </>
          )}

          {/* VIEW 3: SIGN UP */}
          {view === "signup" && (
            <>
              <div className="login-heading">
                <h2>{t.auth.signUpTitle}</h2>
                <p>{t.auth.signUpDesc}</p>
              </div>

              <form onSubmit={handleSignUpSubmit} className="auth-form" noValidate>
                <div className="form-group">
                  <label className="form-label" htmlFor="signup-name">
                    {t.auth.fullNameLabel}
                  </label>
                  <div className="input-with-icon">
                    <User size={18} className="input-icon-left" />
                    <input
                      id="signup-name"
                      type="text"
                      className="form-input with-left-icon"
                      placeholder={t.auth.fullNamePlaceholder}
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      autoComplete="name"
                    />
                  </div>
                </div>

                <div className="form-group">
                  <label className="form-label" htmlFor="signup-mobile">
                    {t.auth.mobileLabel}
                  </label>
                  <div className="phone-input-row">
                    <select
                      aria-label={t.auth.countryCodeLabel}
                      className="form-input country-select"
                      value={countryCode}
                      onChange={(e) => setCountryCode(e.target.value)}
                    >
                      {COUNTRY_CODES.map((c) => (
                        <option key={c.code} value={c.code}>
                          {c.label}
                        </option>
                      ))}
                    </select>
                    <input
                      id="signup-mobile"
                      type="tel"
                      className="form-input"
                      placeholder={t.auth.mobilePlaceholder}
                      value={mobileNumber}
                      onChange={(e) => setMobileNumber(e.target.value)}
                      autoComplete="tel-national"
                    />
                  </div>
                </div>

                <div className="form-group">
                  <label className="form-label" htmlFor="signup-email">
                    {t.auth.emailLabel}
                  </label>
                  <div className="input-with-icon">
                    <Mail size={18} className="input-icon-left" />
                    <input
                      id="signup-email"
                      type="email"
                      className="form-input with-left-icon"
                      placeholder={t.auth.emailPlaceholder}
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      autoComplete="email"
                    />
                  </div>
                </div>

                <div className="form-group">
                  <label className="form-label" htmlFor="signup-password">
                    {t.auth.passwordLabel}
                  </label>
                  <div className="input-with-icon">
                    <Lock size={18} className="input-icon-left" />
                    <input
                      id="signup-password"
                      type={showPassword ? "text" : "password"}
                      className="form-input with-left-icon with-right-icon"
                      placeholder={t.auth.passwordPlaceholder}
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      autoComplete="new-password"
                    />
                    <button
                      type="button"
                      className="password-eye-btn"
                      onClick={() => setShowPassword((prev) => !prev)}
                      aria-label={
                        showPassword ? t.auth.hidePassword : t.auth.showPassword
                      }
                    >
                      {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                    </button>
                  </div>
                </div>

                <div className="form-group">
                  <label className="form-label" htmlFor="signup-confirm">
                    {t.auth.confirmPasswordLabel}
                  </label>
                  <div className="input-with-icon">
                    <Lock size={18} className="input-icon-left" />
                    <input
                      id="signup-confirm"
                      type={showConfirmPassword ? "text" : "password"}
                      className="form-input with-left-icon with-right-icon"
                      placeholder={t.auth.confirmPasswordPlaceholder}
                      value={confirmPassword}
                      onChange={(e) => setConfirmPassword(e.target.value)}
                      autoComplete="new-password"
                    />
                    <button
                      type="button"
                      className="password-eye-btn"
                      onClick={() => setShowConfirmPassword((prev) => !prev)}
                      aria-label={
                        showConfirmPassword ? t.auth.hidePassword : t.auth.showPassword
                      }
                    >
                      {showConfirmPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                    </button>
                  </div>
                </div>

                <label className="checkbox-label">
                  <input
                    type="checkbox"
                    checked={rememberMe}
                    onChange={(e) => setRememberMe(e.target.checked)}
                  />
                  <span>{t.auth.rememberMe}</span>
                </label>

                <button
                  type="submit"
                  className="btn btn-primary auth-submit-btn"
                  disabled={submitting}
                >
                  {t.auth.signUpBtn}
                </button>
              </form>

              <p className="auth-switch-text">
                {t.auth.hasAccountPrompt}{" "}
                <button
                  type="button"
                  className="link-btn strong"
                  onClick={() => switchView("login")}
                >
                  {t.auth.signInLink}
                </button>
              </p>
            </>
          )}

          {/* VIEW 4: FORGOT PASSWORD */}
          {view === "forgot" && (
            <>
              <div className="login-heading">
                <h2>{t.auth.forgotTitle}</h2>
                <p>{t.auth.forgotDesc}</p>
              </div>

              <div className="auth-method-tabs" role="tablist">
                <button
                  type="button"
                  className={`auth-tab ${forgotMethod === "email" ? "active" : ""}`}
                  onClick={() => {
                    clearFeedback();
                    setForgotMethod("email");
                  }}
                >
                  <Mail size={16} />
                  <span>{t.auth.emailTab}</span>
                </button>
                <button
                  type="button"
                  className={`auth-tab ${forgotMethod === "mobile" ? "active" : ""}`}
                  onClick={() => {
                    clearFeedback();
                    setForgotMethod("mobile");
                  }}
                >
                  <Phone size={16} />
                  <span>{t.auth.mobileTab}</span>
                </button>
              </div>

              <form onSubmit={handleForgotSubmit} className="auth-form" noValidate>
                {forgotMethod === "email" ? (
                  <div className="form-group">
                    <label className="form-label" htmlFor="forgot-email">
                      {t.auth.emailLabel}
                    </label>
                    <input
                      id="forgot-email"
                      type="email"
                      className="form-input"
                      placeholder={t.auth.emailPlaceholder}
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                    />
                  </div>
                ) : (
                  <div className="form-group">
                    <label className="form-label" htmlFor="forgot-mobile">
                      {t.auth.mobileLabel}
                    </label>
                    <div className="phone-input-row">
                      <select
                        aria-label={t.auth.countryCodeLabel}
                        className="form-input country-select"
                        value={countryCode}
                        onChange={(e) => setCountryCode(e.target.value)}
                      >
                        {COUNTRY_CODES.map((c) => (
                          <option key={c.code} value={c.code}>
                            {c.label}
                          </option>
                        ))}
                      </select>
                      <input
                        id="forgot-mobile"
                        type="tel"
                        className="form-input"
                        placeholder={t.auth.mobilePlaceholder}
                        value={mobileNumber}
                        onChange={(e) => setMobileNumber(e.target.value)}
                      />
                    </div>
                  </div>
                )}

                <button
                  type="submit"
                  className="btn btn-primary auth-submit-btn"
                  disabled={submitting}
                >
                  {t.auth.sendResetBtn}
                </button>
              </form>

              <p className="auth-switch-text">
                <button
                  type="button"
                  className="link-btn strong"
                  onClick={() => switchView("login")}
                >
                  <ArrowLeft size={14} style={{ verticalAlign: "middle" }} />{" "}
                  {t.auth.backToLogin}
                </button>
              </p>
            </>
          )}

          {/* VIEW 5: RESET PASSWORD WITH CODE */}
          {view === "reset" && (
            <>
              <div className="login-heading">
                <h2>{t.auth.forgotTitle}</h2>
                <p>{t.auth.otpDesc}</p>
              </div>

              {devOtpHint && (
                <div className="alert alert-success">
                  <ShieldCheck size={20} />
                  <span>
                    {t.auth.devOtpNotice} <strong>{devOtpHint}</strong>
                  </span>
                </div>
              )}

              <form onSubmit={handleResetSubmit} className="auth-form" noValidate>
                <div className="form-group">
                  <label className="form-label" htmlFor="reset-otp">
                    {t.auth.otpLabel}
                  </label>
                  <input
                    id="reset-otp"
                    type="text"
                    inputMode="numeric"
                    maxLength={6}
                    className="form-input"
                    placeholder={t.auth.otpPlaceholder}
                    value={otpCode}
                    onChange={(e) => setOtpCode(e.target.value.replace(/\D+/g, ""))}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label" htmlFor="reset-new-pw">
                    {t.auth.newPasswordLabel}
                  </label>
                  <div className="input-with-icon">
                    <Lock size={18} className="input-icon-left" />
                    <input
                      id="reset-new-pw"
                      type={showPassword ? "text" : "password"}
                      className="form-input with-left-icon with-right-icon"
                      placeholder={t.auth.passwordPlaceholder}
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                    />
                    <button
                      type="button"
                      className="password-eye-btn"
                      onClick={() => setShowPassword((prev) => !prev)}
                      aria-label={
                        showPassword ? t.auth.hidePassword : t.auth.showPassword
                      }
                    >
                      {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                    </button>
                  </div>
                </div>

                <button
                  type="submit"
                  className="btn btn-primary auth-submit-btn"
                  disabled={submitting}
                >
                  {t.auth.resetPasswordBtn}
                </button>
              </form>

              <p className="auth-switch-text">
                <button
                  type="button"
                  className="link-btn strong"
                  onClick={() => switchView("login")}
                >
                  <ArrowLeft size={14} style={{ verticalAlign: "middle" }} />{" "}
                  {t.auth.backToLogin}
                </button>
              </p>
            </>
          )}
        </section>
      </main>
    </div>
  );
}
