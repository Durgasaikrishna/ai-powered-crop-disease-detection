const ALLOWED_EXTENSIONS = new Set([".jpg", ".jpeg", ".png", ".webp", ".bmp"]);
const ALLOWED_MIME_TYPES = new Set([
  "image/jpeg",
  "image/jpg",
  "image/png",
  "image/webp",
  "image/bmp",
]);
const MAX_SIZE_BYTES = 10 * 1024 * 1024; // 10 MB

export function validateLeafImageFile(file) {
  if (!file) {
    return { valid: false, code: "NO_FILE" };
  }

  const name = (file.name || "").toLowerCase();
  const dotIdx = name.lastIndexOf(".");
  const ext = dotIdx >= 0 ? name.slice(dotIdx) : "";
  const mime = (file.type || "").toLowerCase();

  if (ext && !ALLOWED_EXTENSIONS.has(ext)) {
    return { valid: false, code: "INVALID_FORMAT", detail: ext };
  }
  if (mime && !ALLOWED_MIME_TYPES.has(mime)) {
    return { valid: false, code: "INVALID_FORMAT", detail: mime };
  }
  if (file.size === 0) {
    return { valid: false, code: "EMPTY_FILE" };
  }
  if (file.size > MAX_SIZE_BYTES) {
    return { valid: false, code: "TOO_LARGE" };
  }
  return { valid: true };
}
