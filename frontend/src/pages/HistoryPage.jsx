import React, { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AlertTriangle,
  BookOpen,
  Camera,
  Download,
  Eye,
  RefreshCw,
  Search,
  Trash2,
  X,
} from "lucide-react";
import EmptyStateIllustration from "../assets/EmptyStateIllustration";
import LoadingSpinner from "../components/LoadingSpinner";
import { useLanguage } from "../context/LanguageContext";
import {
  buildUploadUrl,
  clearAllHistory,
  deleteHistoryRecord,
  getHistory,
  getHistoryDetail,
} from "../services/api";
import {
  downloadDetectionPdfReport,
  downloadHistoryPdfReport,
} from "../utils/pdfExport";

export default function HistoryPage() {
  const navigate = useNavigate();
  const { language, t } = useLanguage();
  const isTe = language === "te";

  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [searchTerm, setSearchTerm] = useState("");
  const [diseaseFilter, setDiseaseFilter] = useState("all");
  const [statusFilter, setStatusFilter] = useState("all");

  const [detailModal, setDetailModal] = useState(null);
  const [confirmClearOpen, setConfirmClearOpen] = useState(false);
  const [busyAction, setBusyAction] = useState(false);

  const fetchHistory = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await getHistory({ limit: 100, offset: 0 });
      setRecords(res.records || []);
    } catch {
      setError(t.history.error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const diseaseOptions = useMemo(() => {
    const unique = new Map();
    records.forEach((r) => {
      if (!unique.has(r.disease_key)) {
        unique.set(r.disease_key, `${r.crop_name} — ${r.disease_name}`);
      }
    });
    return Array.from(unique.entries());
  }, [records]);

  const filteredRecords = useMemo(() => {
    const q = searchTerm.trim().toLowerCase();
    return records.filter((item) => {
      const matchesSearch =
        !q ||
        item.crop_name.toLowerCase().includes(q) ||
        item.disease_name.toLowerCase().includes(q) ||
        String(item.id).includes(q);
      const matchesDisease =
        diseaseFilter === "all" || item.disease_key === diseaseFilter;
      const matchesStatus =
        statusFilter === "all" || item.status.toLowerCase() === statusFilter;
      return matchesSearch && matchesDisease && matchesStatus;
    });
  }, [records, searchTerm, diseaseFilter, statusFilter]);

  const formatDate = (isoString) => {
    try {
      return new Date(isoString).toLocaleString();
    } catch {
      return isoString;
    }
  };

  const handleViewDetails = async (id) => {
    setBusyAction(true);
    try {
      const detail = await getHistoryDetail(id);
      setDetailModal(detail);
    } catch (err) {
      setError(err.message || "Could not load record details.");
    } finally {
      setBusyAction(false);
    }
  };

  const handleDeleteOne = async (id) => {
    const ok = window.confirm(
      isTe
        ? `రికార్డ్ #${id} ను తొలగించాలా?`
        : `Delete detection record #${id}?`
    );
    if (!ok) return;

    setBusyAction(true);
    try {
      await deleteHistoryRecord(id);
      setRecords((prev) => prev.filter((item) => item.id !== id));
      if (detailModal?.record?.id === id) setDetailModal(null);
    } catch (err) {
      setError(err.message || "Could not delete record.");
    } finally {
      setBusyAction(false);
    }
  };

  const handleConfirmClearAll = async () => {
    setBusyAction(true);
    try {
      await clearAllHistory();
      setRecords([]);
      setConfirmClearOpen(false);
      setDetailModal(null);
    } catch (err) {
      setError(err.message || "Could not clear history.");
    } finally {
      setBusyAction(false);
    }
  };

  const handleExportAllPdf = async () => {
    setBusyAction(true);
    try {
      await downloadHistoryPdfReport();
    } catch (err) {
      setError(err.message || "Could not export PDF.");
    } finally {
      setBusyAction(false);
    }
  };

  const handleExportSinglePdf = async (id) => {
    setBusyAction(true);
    try {
      await downloadDetectionPdfReport(id);
    } catch (err) {
      setError(err.message || "Could not export report PDF.");
    } finally {
      setBusyAction(false);
    }
  };

  return (
    <div>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "12px",
          marginBottom: "18px",
        }}
      >
        <div>
          <h1 style={{ color: "var(--heading-color)", margin: "0 0 6px" }}>
            {t.history.title}
          </h1>
          <p style={{ color: "var(--text-muted)", margin: 0 }}>{t.history.subtitle}</p>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={fetchHistory}
            disabled={busyAction}
          >
            <RefreshCw size={18} />
            <span>{t.history.refreshBtn}</span>
          </button>

          {records.length > 0 && (
            <>
              <button
                type="button"
                className="btn btn-primary"
                onClick={handleExportAllPdf}
                disabled={busyAction}
              >
                <Download size={18} />
                <span>{isTe ? "PDF ఎగుమతి" : "Export PDF"}</span>
              </button>
              <button
                type="button"
                className="btn btn-danger-outline"
                onClick={() => setConfirmClearOpen(true)}
                disabled={busyAction}
              >
                <Trash2 size={18} />
                <span>{isTe ? "అన్నీ తొలగించు" : "Clear All"}</span>
              </button>
            </>
          )}
        </div>
      </div>

      {/* Search & Filter Controls */}
      {records.length > 0 && (
        <div className="filter-bar card" style={{ marginBottom: "20px" }}>
          <div className="input-with-icon" style={{ flex: 1, minWidth: "220px" }}>
            <Search size={18} className="input-icon-left" />
            <input
              type="text"
              className="form-input with-left-icon"
              placeholder={
                isTe
                  ? "పంట, వ్యాధి లేదా ID తో వెతకండి..."
                  : "Search by crop, disease, or ID..."
              }
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>

          <select
            aria-label="Filter by disease"
            className="form-input"
            style={{ maxWidth: "240px" }}
            value={diseaseFilter}
            onChange={(e) => setDiseaseFilter(e.target.value)}
          >
            <option value="all">{isTe ? "అన్ని వ్యాధులు" : "All Diseases"}</option>
            {diseaseOptions.map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by status"
            className="form-input"
            style={{ maxWidth: "170px" }}
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option value="all">{isTe ? "అన్ని స్థితులు" : "All Status"}</option>
            <option value="healthy">{t.results.healthyBadge}</option>
            <option value="infected">{t.results.infectedBadge}</option>
          </select>
        </div>
      )}

      {loading ? (
        <LoadingSpinner title={t.history.loading} />
      ) : error ? (
        <div className="alert alert-danger">
          <AlertTriangle size={22} />
          <span>{error}</span>
        </div>
      ) : records.length === 0 ? (
        <EmptyStateIllustration
          title={t.history.emptyTitle}
          description={t.history.emptyDesc}
          action={
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => navigate("/detect")}
            >
              <Camera size={18} />
              <span>{t.home.startBtn}</span>
            </button>
          }
        />
      ) : filteredRecords.length === 0 ? (
        <EmptyStateIllustration
          title={isTe ? "ఫలితాలు లభించలేదు" : "No Matching Records"}
          description={
            isTe
              ? "మీ శోధన లేదా ఫిల్టర్‌కు సరిపోయే రికార్డులు లేవు."
              : "Try clearing or changing your search and filter options."
          }
          action={
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => {
                setSearchTerm("");
                setDiseaseFilter("all");
                setStatusFilter("all");
              }}
            >
              <span>{isTe ? "ఫిల్టర్లు తొలగించు" : "Reset Filters"}</span>
            </button>
          }
        />
      ) : (
        <div className="history-grid">
          {filteredRecords.map((item) => (
            <article className="card" key={item.id}>
              {item.image_filename && (
                <img
                  src={buildUploadUrl(item.image_filename)}
                  alt={`${item.crop_name} - ${item.disease_name}`}
                  className="history-thumb"
                  loading="lazy"
                />
              )}
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginTop: "12px",
                  gap: "8px",
                }}
              >
                <span style={{ fontSize: "0.85rem", color: "var(--text-muted)", fontWeight: 600 }}>
                  {t.history.idLabel}: #{item.id}
                </span>
                <span
                  className={`status-badge ${
                    item.status === "healthy" ? "status-healthy" : "status-infected"
                  }`}
                >
                  {item.status === "healthy"
                    ? t.results.healthyBadge
                    : t.results.infectedBadge}
                </span>
              </div>

              <h3 style={{ margin: "10px 0 4px", color: "var(--heading-color)" }}>
                {item.crop_name} — {item.disease_name}
              </h3>
              <p style={{ margin: "4px 0", fontWeight: 600 }}>
                {t.history.confidenceLabel}: {item.confidence_percent}%
              </p>
              <p style={{ margin: "4px 0 14px", fontSize: "0.88rem", color: "var(--text-muted)" }}>
                {t.history.dateLabel}: {formatDate(item.detected_at)}
              </p>

              <div className="history-card-actions">
                <button
                  type="button"
                  className="btn btn-primary"
                  onClick={() => handleViewDetails(item.id)}
                  disabled={busyAction}
                >
                  <Eye size={16} />
                  <span>{isTe ? "వివరాలు" : "Details"}</span>
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => handleExportSinglePdf(item.id)}
                  disabled={busyAction}
                  title="Download PDF"
                >
                  <Download size={16} />
                  <span>PDF</span>
                </button>
                <button
                  type="button"
                  className="btn btn-danger-outline"
                  onClick={() => handleDeleteOne(item.id)}
                  disabled={busyAction}
                  aria-label={`Delete record ${item.id}`}
                >
                  <Trash2 size={16} />
                </button>
              </div>
            </article>
          ))}
        </div>
      )}

      {/* Confirmation Modal for Clear All */}
      {confirmClearOpen && (
        <div className="modal-backdrop" role="dialog" aria-modal="true">
          <div className="modal-card card">
            <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
              {isTe ? "మొత్తం చరిత్రను తొలగించాలా?" : "Clear All Detection History?"}
            </h3>
            <p style={{ color: "var(--text-muted)" }}>
              {isTe
                ? "ఈ చర్య ద్వారా సేవ్ చేసిన అన్ని పరీక్ష రికార్డులు శాశ్వతంగా తొలగించబడతాయి."
                : "This will permanently remove all saved detection records from your history."}
            </p>
            <div style={{ display: "flex", gap: "10px", justifyContent: "flex-end", flexWrap: "wrap" }}>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setConfirmClearOpen(false)}
              >
                {isTe ? "రద్దు చేయి" : "Cancel"}
              </button>
              <button
                type="button"
                className="btn btn-danger-outline"
                onClick={handleConfirmClearAll}
                disabled={busyAction}
              >
                <Trash2 size={16} />
                <span>{isTe ? "అవును, తొలగించు" : "Yes, Clear All"}</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Complete Prediction Details Modal */}
      {detailModal && (
        <div className="modal-backdrop" role="dialog" aria-modal="true">
          <div className="modal-card card modal-wide">
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                gap: "12px",
                marginBottom: "12px",
              }}
            >
              <h2 style={{ margin: 0, color: "var(--heading-color)" }}>
                #{detailModal.record.id} — {detailModal.record.crop_name} (
                {detailModal.record.disease_name})
              </h2>
              <button
                type="button"
                className="hamburger-btn"
                style={{ display: "grid" }}
                aria-label="Close details"
                onClick={() => setDetailModal(null)}
              >
                <X size={20} />
              </button>
            </div>

            {detailModal.record.image_filename && (
              <img
                src={buildUploadUrl(detailModal.record.image_filename)}
                alt={detailModal.record.disease_name}
                className="preview-frame"
                style={{ maxHeight: "240px", marginBottom: "14px" }}
              />
            )}

            <p style={{ margin: "6px 0" }}>
              <strong>{t.history.confidenceLabel}:</strong>{" "}
              {detailModal.record.confidence_percent}% |{" "}
              <strong>{t.history.dateLabel}:</strong>{" "}
              {formatDate(detailModal.record.detected_at)}
            </p>

            {detailModal.advisory && (
              <div style={{ marginTop: "12px" }}>
                <p>
                  {isTe
                    ? detailModal.advisory.summary.te
                    : detailModal.advisory.summary.en}
                </p>
                <h4 style={{ color: "var(--heading-color)", marginBottom: "6px" }}>
                  {t.results.symptomsTitle}
                </h4>
                <ul className="list-clean">
                  {(isTe
                    ? detailModal.advisory.symptoms.te
                    : detailModal.advisory.symptoms.en
                  ).map((s) => (
                    <li key={s}>{s}</li>
                  ))}
                </ul>
              </div>
            )}

            <div style={{ display: "flex", gap: "10px", flexWrap: "wrap", marginTop: "16px" }}>
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => {
                  const key = detailModal.record.disease_key;
                  setDetailModal(null);
                  navigate(`/advisory?disease=${encodeURIComponent(key)}`);
                }}
              >
                <BookOpen size={18} />
                <span>{t.history.viewAdvisoryBtn}</span>
              </button>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => handleExportSinglePdf(detailModal.record.id)}
              >
                <Download size={18} />
                <span>{isTe ? "PDF డౌన్‌లోడ్" : "Download PDF"}</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
