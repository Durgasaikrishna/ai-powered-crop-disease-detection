import { buildApiUrl, getStoredToken } from "../services/api";

function triggerBlobDownload(blob, filename) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export async function downloadDetectionPdfReport(detectionId) {
  const token = getStoredToken();
  const res = await fetch(buildApiUrl(`/api/history/${detectionId}/pdf`), {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (!res.ok) {
    throw new Error(`PDF export failed (${res.status})`);
  }
  const blob = await res.blob();
  triggerBlobDownload(blob, `kisanleaf_report_${detectionId}.pdf`);
}

export async function downloadHistoryPdfReport() {
  const token = getStoredToken();
  const res = await fetch(buildApiUrl("/api/history/export/pdf"), {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (!res.ok) {
    throw new Error(`History PDF export failed (${res.status})`);
  }
  const blob = await res.blob();
  triggerBlobDownload(blob, "kisanleaf_detection_history.pdf");
}
