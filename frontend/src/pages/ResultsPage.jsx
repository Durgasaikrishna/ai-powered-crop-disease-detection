import React, { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import {
  AlertTriangle,
  ArrowLeft,
  Camera,
  CheckCircle2,
  Download,
  ShieldAlert,
} from "lucide-react";
import RecommendedProductsSection from "../components/RecommendedProductsSection";
import { useLanguage } from "../context/LanguageContext";
import { buildUploadUrl } from "../services/api";
import { downloadDetectionPdfReport } from "../utils/pdfExport";

export default function ResultsPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const { language, t } = useLanguage();
  const [pdfBusy, setPdfBusy] = useState(false);
  const [pdfError, setPdfError] = useState("");

  const state = location.state;
  const result = state?.result;
  const previewUrl =
    state?.previewUrl ||
    (result?.image_filename ? buildUploadUrl(result.image_filename) : "");

  if (!result) {
    return (
      <div className="card" style={{ maxWidth: "660px", margin: "24px auto" }}>
        <h2 style={{ marginTop: 0, color: "var(--heading-color)" }}>
          {t.results.noDataTitle}
        </h2>
        <p style={{ color: "var(--text-muted)" }}>{t.results.noDataDesc}</p>
        <div style={{ display: "flex", gap: "12px", flexWrap: "wrap" }}>
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => navigate("/detect")}
          >
            <Camera size={20} />
            <span>{t.results.scanAnotherBtn}</span>
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => navigate("/home")}
          >
            <ArrowLeft size={20} />
            <span>{t.results.backHomeBtn}</span>
          </button>
        </div>
      </div>
    );
  }

  const isTe = language === "te";
  const cropDisplay = isTe ? result.crop_name_te || result.crop_name : result.crop_name;
  const diseaseDisplay = isTe
    ? result.disease_name_te || result.disease_name
    : result.disease_name;
  const advisory = result.advisory;
  const disclaimerText =
    (isTe ? result.disclaimer?.te : result.disclaimer?.en) ||
    t.results.defaultDisclaimer;

  const statusBadgeClass = result.is_uncertain
    ? "status-uncertain"
    : result.is_healthy
    ? "status-healthy"
    : "status-infected";

  const statusLabel = result.is_uncertain
    ? t.results.uncertainBadge
    : result.is_healthy
    ? t.results.healthyBadge
    : t.results.infectedBadge;

  const handleDownloadPdf = async () => {
    if (!result.detection_id) return;
    setPdfBusy(true);
    setPdfError("");
    try {
      await downloadDetectionPdfReport(result.detection_id);
    } catch (err) {
      setPdfError(err.message || "PDF download failed.");
    } finally {
      setPdfBusy(false);
    }
  };

  return (
    <div style={{ maxWidth: "980px", margin: "0 auto" }}>
      <h1 style={{ color: "var(--heading-color)", marginBottom: "18px" }}>
        {t.results.title}
      </h1>

      <section className="card grid-2" style={{ alignItems: "center" }}>
        <div>
          {previewUrl && (
            <img
              src={previewUrl}
              alt={`${cropDisplay} leaf`}
              className="preview-frame"
            />
          )}
        </div>

        <div>
          <span className={`status-badge ${statusBadgeClass}`}>
            {result.is_healthy ? (
              <CheckCircle2 size={18} />
            ) : (
              <AlertTriangle size={18} />
            )}
            <span>{statusLabel}</span>
          </span>

          <div style={{ marginTop: "16px" }}>
            <div style={{ fontSize: "0.9rem", color: "var(--text-muted)", fontWeight: 600 }}>
              {t.results.cropLabel}
            </div>
            <div style={{ fontSize: "1.35rem", fontWeight: 700, color: "var(--heading-color)" }}>
              {cropDisplay}
            </div>
          </div>

          <div style={{ marginTop: "14px" }}>
            <div style={{ fontSize: "0.9rem", color: "var(--text-muted)", fontWeight: 600 }}>
              {t.results.diseaseLabel}
            </div>
            <div style={{ fontSize: "1.45rem", fontWeight: 700 }}>
              {diseaseDisplay}
            </div>
          </div>

          <div style={{ marginTop: "18px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontWeight: 700 }}>
              <span>{t.results.confidenceLabel}</span>
              <span>{result.confidence_percent}%</span>
            </div>
            <div className="confidence-track">
              <div
                className="confidence-fill"
                style={{
                  width: `${Math.min(100, Math.max(0, result.confidence_percent))}%`,
                }}
              />
            </div>
          </div>
        </div>
      </section>

      {result.is_uncertain && (
        <div className="alert alert-warning">
          <AlertTriangle size={24} />
          <div>
            <strong>{t.results.uncertainBadge}</strong>
            <p style={{ margin: "6px 0 0" }}>
              {isTe ? result.message_te : result.message}
            </p>
          </div>
        </div>
      )}

      {advisory && !result.is_uncertain && (
        <div style={{ marginTop: "20px", display: "grid", gap: "18px" }}>
          <section className="card">
            <h2 style={{ marginTop: 0, color: "var(--heading-color)" }}>
              {t.results.summaryTitle}
            </h2>
            <p style={{ marginBottom: 0, fontSize: "1.06rem" }}>
              {isTe ? advisory.summary.te : advisory.summary.en}
            </p>
          </section>

          <section className="grid-3">
            <article className="card">
              <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                {t.results.symptomsTitle}
              </h3>
              <ul className="list-clean">
                {(isTe ? advisory.symptoms.te : advisory.symptoms.en).map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </article>

            <article className="card">
              <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                {t.results.preventionTitle}
              </h3>
              <ul className="list-clean">
                {(isTe ? advisory.prevention.te : advisory.prevention.en).map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </article>

            <article className="card">
              <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                {t.results.treatmentTitle}
              </h3>
              <ul className="list-clean">
                {(isTe ? advisory.treatments.te : advisory.treatments.en).map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </article>
          </section>

          {(advisory.causes || advisory.organic_treatments || advisory.chemical_options) && (
            <section className="grid-2">
              {advisory.causes && (
                <article className="card">
                  <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                    {isTe ? "వ్యాధి కారణాలు" : "Likely Causes"}
                  </h3>
                  <ul className="list-clean">
                    {(isTe ? advisory.causes.te : advisory.causes.en).map((c) => (
                      <li key={c}>{c}</li>
                    ))}
                  </ul>
                </article>
              )}

              {advisory.fertilizer_irrigation && (
                <article className="card">
                  <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                    {isTe
                      ? "ఎరువులు & నీటి యాజమాన్యం"
                      : "Fertilizer & Irrigation Guidance"}
                  </h3>
                  <ul className="list-clean">
                    {(isTe
                      ? advisory.fertilizer_irrigation.te
                      : advisory.fertilizer_irrigation.en
                    ).map((f) => (
                      <li key={f}>{f}</li>
                    ))}
                  </ul>
                </article>
              )}
            </section>
          )}
        </div>
      )}

      {/* Recommended Products for Your Plant */}
      <RecommendedProductsSection
        cropName={result.crop_name}
        diseaseKey={result.disease_key}
        diseaseName={result.disease_name}
        confidence={result.confidence}
        isUncertain={result.is_uncertain}
      />

      {/* Mandatory Safety & Officer Verification Warning */}
      <div className="alert alert-warning" style={{ marginTop: "22px" }}>
        <ShieldAlert size={24} />
        <div>
          <strong>{t.results.warningTitle}</strong>
          <p style={{ margin: "4px 0 0" }}>{disclaimerText}</p>
        </div>
      </div>

      {pdfError && (
        <div className="alert alert-danger">
          <AlertTriangle size={20} />
          <span>{pdfError}</span>
        </div>
      )}

      <div style={{ display: "flex", gap: "12px", flexWrap: "wrap", marginTop: "20px" }}>
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate("/home")}
        >
          <ArrowLeft size={20} />
          <span>{t.results.backHomeBtn}</span>
        </button>
        <button
          type="button"
          className="btn btn-primary"
          onClick={() => navigate("/detect")}
        >
          <Camera size={20} />
          <span>{t.results.scanAnotherBtn}</span>
        </button>
        {result.detection_id && (
          <button
            type="button"
            className="btn btn-secondary"
            disabled={pdfBusy}
            onClick={handleDownloadPdf}
          >
            <Download size={20} />
            <span>
              {pdfBusy ? "..." : isTe ? "PDF రిపోర్ట్ డౌన్‌లోడ్" : "Download PDF Report"}
            </span>
          </button>
        )}
      </div>
    </div>
  );
}
