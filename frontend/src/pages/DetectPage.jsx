import React, { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AlertTriangle,
  BookOpen,
  Camera,
  CheckCircle2,
  Download,
  FileText,
  ImagePlus,
  RefreshCw,
  Search,
  ShieldAlert,
  UploadCloud,
  X,
} from "lucide-react";
import LoadingSpinner from "../components/LoadingSpinner";
import RecommendedProductsSection from "../components/RecommendedProductsSection";
import { useLanguage } from "../context/LanguageContext";
import { getHealth, predictDisease } from "../services/api";
import { downloadDetectionPdfReport } from "../utils/pdfExport";
import { validateLeafImageFile } from "../utils/validation";

export default function DetectPage() {
  const navigate = useNavigate();
  const { language, t } = useLanguage();
  const isTe = language === "te";

  const fileInputRef = useRef(null);
  const mobileCameraInputRef = useRef(null);
  const videoRef = useRef(null);
  const streamRef = useRef(null);

  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [isDragging, setIsDragging] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [healthInfo, setHealthInfo] = useState(null);
  const [cameraOpen, setCameraOpen] = useState(false);
  const [predictionResult, setPredictionResult] = useState(null);
  const [pdfBusy, setPdfBusy] = useState(false);

  useEffect(() => {
    let active = true;
    getHealth()
      .then((info) => {
        if (active) setHealthInfo(info);
      })
      .catch(() => {
        if (active) setHealthInfo(null);
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  useEffect(() => {
    return () => {
      stopCameraStream();
    };
  }, []);

  const stopCameraStream = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
  };

  const getValidationErrorText = (code) => {
    if (code === "INVALID_FORMAT") {
      return isTe
        ? "సరైన చిత్రం ఫార్మాట్ (JPG, PNG, WEBP, BMP) మాత్రమే ఎంచుకోండి."
        : "Unsupported image format. Please select a JPG, PNG, WEBP, or BMP image.";
    }
    if (code === "TOO_LARGE") {
      return isTe
        ? "ఫోటో పరిమాణం 10 MB కంటే తక్కువగా ఉండాలి."
        : "Image exceeds the 10 MB limit. Please choose a smaller photo.";
    }
    return t.detect.noImageError;
  };

  const handleFileSelected = (file) => {
    if (!file) return;
    setErrorMsg("");
    setPredictionResult(null);

    const check = validateLeafImageFile(file);
    if (!check.valid) {
      setErrorMsg(getValidationErrorText(check.code));
      return;
    }

    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
    const droppedFile = e.dataTransfer?.files?.[0];
    if (droppedFile) {
      handleFileSelected(droppedFile);
    }
  };

  const handleOpenCamera = async () => {
    setErrorMsg("");
    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: { ideal: "environment" } },
          audio: false,
        });
        streamRef.current = stream;
        setCameraOpen(true);
        setTimeout(() => {
          if (videoRef.current) {
            videoRef.current.srcObject = stream;
          }
        }, 60);
        return;
      } catch {
        if (mobileCameraInputRef.current) {
          mobileCameraInputRef.current.click();
          return;
        }
        setErrorMsg(t.detect.cameraError);
      }
    } else if (mobileCameraInputRef.current) {
      mobileCameraInputRef.current.click();
    } else {
      setErrorMsg(t.detect.cameraError);
    }
  };

  const handleCaptureFrame = () => {
    const video = videoRef.current;
    if (!video || !video.videoWidth) return;

    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    canvas.toBlob(
      (blob) => {
        if (blob) {
          const capturedFile = new File([blob], `camera_leaf_${Date.now()}.jpg`, {
            type: "image/jpeg",
          });
          handleFileSelected(capturedFile);
        }
        stopCameraStream();
        setCameraOpen(false);
      },
      "image/jpeg",
      0.92
    );
  };

  const handleCloseCamera = () => {
    stopCameraStream();
    setCameraOpen(false);
  };

  const handleClear = () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(null);
    setPreviewUrl("");
    setErrorMsg("");
    setPredictionResult(null);
  };

  const handleDetect = async () => {
    if (!selectedFile) {
      setErrorMsg(t.detect.noImageError);
      return;
    }

    setIsLoading(true);
    setErrorMsg("");
    try {
      const result = await predictDisease(selectedFile);
      setPredictionResult(result);
    } catch (err) {
      const localized = isTe && err.messageTe ? err.messageTe : err.message;
      setErrorMsg(localized || "Prediction failed. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleDownloadPdf = async () => {
    if (!predictionResult?.detection_id) return;
    setPdfBusy(true);
    try {
      await downloadDetectionPdfReport(predictionResult.detection_id);
    } catch (err) {
      setErrorMsg(err.message || "Could not export PDF report.");
    } finally {
      setPdfBusy(false);
    }
  };

  const statusBadgeClass = predictionResult?.is_uncertain
    ? "status-uncertain"
    : predictionResult?.is_healthy
    ? "status-healthy"
    : "status-infected";

  const statusLabel = predictionResult?.is_uncertain
    ? t.results.uncertainBadge
    : predictionResult?.is_healthy
    ? t.results.healthyBadge
    : t.results.infectedBadge;

  return (
    <div style={{ maxWidth: "880px", margin: "0 auto" }}>
      <h1 style={{ color: "var(--heading-color)", marginBottom: "8px" }}>
        {t.detect.title}
      </h1>
      <p style={{ color: "var(--text-muted)", marginTop: 0 }}>{t.detect.subtitle}</p>

      {/* Model Readiness Banner */}
      {healthInfo && (
        <div
          className={`alert ${
            healthInfo.model_ready ? "alert-success" : "alert-warning"
          }`}
        >
          {healthInfo.model_ready ? (
            <CheckCircle2 size={22} />
          ) : (
            <AlertTriangle size={22} />
          )}
          <div>
            <strong>
              {healthInfo.model_ready
                ? t.detect.modelCheckReady
                : t.detect.modelCheckNotReady}
            </strong>
            {!healthInfo.model_ready && (
              <p style={{ margin: "4px 0 0", fontSize: "0.94rem" }}>
                {isTe ? healthInfo.message_te : healthInfo.message}
              </p>
            )}
          </div>
        </div>
      )}

      {/* Photo Tips */}
      <section className="card" style={{ marginBottom: "20px" }}>
        <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
          {t.detect.tipsTitle}
        </h3>
        <ul className="list-clean">
          {t.detect.tips.map((tip) => (
            <li key={tip}>{tip}</li>
          ))}
        </ul>
      </section>

      {/* Main Upload / Camera Card */}
      <section className="card">
        {isLoading ? (
          <LoadingSpinner
            title={t.detect.loadingTitle}
            description={t.detect.loadingDesc}
          />
        ) : (
          <>
            <input
              ref={fileInputRef}
              type="file"
              accept="image/jpeg,image/png,image/webp,image/bmp"
              style={{ display: "none" }}
              onChange={(e) => handleFileSelected(e.target.files?.[0])}
            />
            <input
              ref={mobileCameraInputRef}
              type="file"
              accept="image/*"
              capture="environment"
              style={{ display: "none" }}
              onChange={(e) => handleFileSelected(e.target.files?.[0])}
            />

            {!previewUrl ? (
              <div
                className={`upload-box ${isDragging ? "dragging" : ""}`}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                role="region"
                aria-label="Drag and drop crop leaf image upload"
              >
                <UploadCloud size={48} color="var(--green-700)" />
                <p style={{ fontWeight: 700, margin: "12px 0 6px" }}>
                  {isTe
                    ? "ఆకు ఫోటోను ఇక్కడ డ్రాగ్ & డ్రాప్ చేయండి లేదా ఎంచుకోండి"
                    : "Drag & drop your crop leaf image here, or choose below"}
                </p>
                <p style={{ margin: "0 0 20px", fontSize: "0.88rem", color: "var(--text-muted)" }}>
                  JPG, PNG, WEBP, BMP (Max 10 MB)
                </p>
                <div
                  style={{
                    display: "flex",
                    flexWrap: "wrap",
                    justifyContent: "center",
                    gap: "12px",
                  }}
                >
                  <button
                    type="button"
                    className="btn btn-primary"
                    onClick={() => fileInputRef.current?.click()}
                  >
                    <ImagePlus size={20} />
                    <span>{t.detect.uploadBtn}</span>
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={handleOpenCamera}
                  >
                    <Camera size={20} />
                    <span>{t.detect.cameraBtn}</span>
                  </button>
                </div>
              </div>
            ) : (
              <div>
                <img
                  src={previewUrl}
                  alt="Uploaded crop leaf preview"
                  className="preview-frame"
                />
                {!predictionResult && (
                  <div
                    style={{
                      display: "flex",
                      flexWrap: "wrap",
                      gap: "12px",
                      marginTop: "18px",
                    }}
                  >
                    <button
                      type="button"
                      className="btn btn-primary"
                      onClick={handleDetect}
                    >
                      <Search size={20} />
                      <span>{t.detect.detectBtn}</span>
                    </button>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      onClick={handleClear}
                    >
                      <RefreshCw size={18} />
                      <span>{t.detect.clearBtn}</span>
                    </button>
                  </div>
                )}
              </div>
            )}

            {cameraOpen && (
              <div className="camera-modal">
                <video
                  ref={videoRef}
                  autoPlay
                  playsInline
                  muted
                  className="camera-video"
                />
                <div
                  style={{
                    display: "flex",
                    justifyContent: "center",
                    gap: "12px",
                    marginTop: "14px",
                    flexWrap: "wrap",
                  }}
                >
                  <button
                    type="button"
                    className="btn btn-primary"
                    onClick={handleCaptureFrame}
                  >
                    <Camera size={20} />
                    <span>{t.detect.capturePhotoBtn}</span>
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={handleCloseCamera}
                  >
                    <X size={20} />
                    <span>{t.detect.closeCameraBtn}</span>
                  </button>
                </div>
              </div>
            )}

            {errorMsg && (
              <div className="alert alert-danger" role="alert">
                <AlertTriangle size={22} />
                <div>{errorMsg}</div>
              </div>
            )}
          </>
        )}
      </section>

      {/* Inline Prediction Result Panel */}
      {predictionResult && (
        <>
        <section className="card result-highlight" style={{ marginTop: "22px" }}>
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              flexWrap: "wrap",
              gap: "10px",
              marginBottom: "14px",
            }}
          >
            <h2 style={{ margin: 0, color: "var(--heading-color)" }}>
              {t.results.title}
            </h2>
            <span className={`status-badge ${statusBadgeClass}`}>
              {predictionResult.is_healthy ? (
                <CheckCircle2 size={18} />
              ) : (
                <AlertTriangle size={18} />
              )}
              <span>{statusLabel}</span>
            </span>
          </div>

          <div className="grid-2">
            <div>
              <div style={{ fontSize: "0.88rem", color: "var(--text-muted)", fontWeight: 600 }}>
                {t.results.cropLabel}
              </div>
              <div style={{ fontSize: "1.25rem", fontWeight: 700, color: "var(--heading-color)" }}>
                {isTe
                  ? predictionResult.crop_name_te || predictionResult.crop_name
                  : predictionResult.crop_name}
              </div>
            </div>
            <div>
              <div style={{ fontSize: "0.88rem", color: "var(--text-muted)", fontWeight: 600 }}>
                {t.results.diseaseLabel}
              </div>
              <div style={{ fontSize: "1.25rem", fontWeight: 700 }}>
                {isTe
                  ? predictionResult.disease_name_te || predictionResult.disease_name
                  : predictionResult.disease_name}
              </div>
            </div>
          </div>

          <div style={{ marginTop: "16px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontWeight: 700 }}>
              <span>{t.results.confidenceLabel}</span>
              <span>{predictionResult.confidence_percent}%</span>
            </div>
            <div className="confidence-track">
              <div
                className="confidence-fill"
                style={{
                  width: `${Math.min(100, Math.max(0, predictionResult.confidence_percent))}%`,
                }}
              />
            </div>
          </div>

          {predictionResult.is_uncertain ? (
            <div className="alert alert-warning" style={{ marginTop: "16px" }}>
              <AlertTriangle size={20} />
              <span>
                {isTe ? predictionResult.message_te : predictionResult.message}
              </span>
            </div>
          ) : (
            predictionResult.advisory && (
              <div style={{ marginTop: "16px" }}>
                <strong style={{ color: "var(--heading-color)" }}>
                  {t.results.summaryTitle}:
                </strong>
                <p style={{ margin: "6px 0 0" }}>
                  {isTe
                    ? predictionResult.advisory.summary.te
                    : predictionResult.advisory.summary.en}
                </p>
              </div>
            )
          )}

          <div className="alert alert-warning" style={{ marginTop: "16px" }}>
            <ShieldAlert size={20} />
            <span>
              {(isTe
                ? predictionResult.disclaimer?.te
                : predictionResult.disclaimer?.en) || t.results.defaultDisclaimer}
            </span>
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", gap: "10px", marginTop: "16px" }}>
            {!predictionResult.is_uncertain && (
              <button
                type="button"
                className="btn btn-primary"
                onClick={() =>
                  navigate(
                    `/advisory?disease=${encodeURIComponent(predictionResult.disease_key)}`
                  )
                }
              >
                <BookOpen size={18} />
                <span>
                  {isTe ? "వ్యవసాయ సలహా చూడండి" : "View Agricultural Advisory"}
                </span>
              </button>
            )}
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() =>
                navigate("/results", {
                  state: { result: predictionResult, previewUrl },
                })
              }
            >
              <FileText size={18} />
              <span>{isTe ? "పూర్తి రిపోర్ట్" : "Full Report"}</span>
            </button>
            {predictionResult.detection_id && (
              <button
                type="button"
                className="btn btn-secondary"
                disabled={pdfBusy}
                onClick={handleDownloadPdf}
              >
                <Download size={18} />
                <span>
                  {pdfBusy
                    ? "..."
                    : isTe
                    ? "PDF డౌన్‌లోడ్"
                    : "Download PDF"}
                </span>
              </button>
            )}
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handleClear}
            >
              <RefreshCw size={18} />
              <span>{t.results.scanAnotherBtn}</span>
            </button>
          </div>
        </section>

        <RecommendedProductsSection
          cropName={predictionResult.crop_name}
          diseaseKey={predictionResult.disease_key}
          diseaseName={predictionResult.disease_name}
          confidence={predictionResult.confidence}
          isUncertain={predictionResult.is_uncertain}
        />
      </>
      )}
    </div>
  );
}
