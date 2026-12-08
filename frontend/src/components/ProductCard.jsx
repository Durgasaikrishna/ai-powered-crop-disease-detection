import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { CheckCircle2, Edit3, ExternalLink, ImageOff, Trash2 } from "lucide-react";
import { buildProductImageUrl } from "../services/api";

export default function ProductCard({
  product,
  showAdminActions = false,
  onEdit,
  onDelete,
}) {
  const navigate = useNavigate();
  const [imgError, setImgError] = useState(false);

  const imageSrc = buildProductImageUrl(product.image_url);
  const showPhoto = Boolean(imageSrc) && !imgError;

  const formattedDiseases = (product.target_diseases || [])
    .map((d) => d.replace("___", " - ").replaceAll("_", " "))
    .slice(0, 3)
    .join(", ");

  return (
    <article className="product-card card">
      <div>
        <div className="product-image-box">
          {showPhoto ? (
            <img
              src={imageSrc}
              alt={`${product.brand} ${product.product_name}`}
              className="product-thumb"
              loading="lazy"
              onError={() => setImgError(true)}
            />
          ) : (
            <div className="product-thumb-fallback">
              <ImageOff size={28} />
              <span>Photo unavailable — add verified photo</span>
            </div>
          )}
        </div>

        <div style={{ display: "flex", gap: "6px", flexWrap: "wrap", marginTop: "12px" }}>
          <span className="category-badge">{product.category}</span>
          {product.verification_status === "verified" && (
            <span className="verified-badge">
              <CheckCircle2 size={12} /> Verified
            </span>
          )}
          {product.pack_size && (
            <span className="pack-badge">{product.pack_size}</span>
          )}
        </div>

        <h3 style={{ margin: "10px 0 4px", color: "var(--heading-color)" }}>
          {product.product_name}
        </h3>
        <p style={{ margin: "0 0 8px", fontSize: "0.86rem", color: "var(--text-muted)" }}>
          <strong>Brand:</strong> {product.brand}
        </p>

        {/* INR Price & Verified Discount */}
        <div className="price-row">
          <span className="price-inr">{product.price_formatted}</span>
          {product.pack_size && (
            <span className="price-pack">/ {product.pack_size}</span>
          )}
          {product.original_price_formatted && product.discount_percent > 0 && (
            <>
              <span className="price-mrp">{product.original_price_formatted}</span>
              <span className="discount-badge">{product.discount_percent}% off</span>
            </>
          )}
        </div>
        <div style={{ fontSize: "0.78rem", color: "var(--text-muted)", marginBottom: "8px" }}>
          Price verified: {product.last_price_updated || "Not specified"} ({product.info_source})
        </div>

        <p style={{ margin: "4px 0", fontSize: "0.87rem" }}>
          <strong>Target Crops:</strong> {(product.supported_crops || []).join(", ")}
        </p>
        <p style={{ margin: "4px 0 8px", fontSize: "0.87rem" }}>
          <strong>Target Diseases:</strong> {formattedDiseases}
          {(product.target_diseases || []).length > 3 ? "..." : ""}
        </p>

        {product.why_recommended && (
          <p style={{ margin: "6px 0", fontSize: "0.88rem", color: "var(--heading-color)" }}>
            <strong>Why Recommended:</strong> {product.why_recommended}
          </p>
        )}

        <p style={{ margin: "6px 0 12px", fontSize: "0.84rem", color: "var(--warn-text)" }}>
          <strong>Safety:</strong> {product.safety_information}
        </p>
      </div>

      <div className="history-card-actions">
        <button
          type="button"
          className="btn btn-primary"
          onClick={() => navigate(`/products/${product.product_id}`)}
        >
          <span>View Details</span>
        </button>

        {product.purchase_url && (
          <a
            href={product.purchase_url}
            target="_blank"
            rel="noopener noreferrer"
            className="btn btn-secondary"
          >
            <span>Buy Now</span>
            <ExternalLink size={15} />
          </a>
        )}

        {showAdminActions && (
          <>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => onEdit?.(product)}
              aria-label={`Edit ${product.product_name}`}
            >
              <Edit3 size={15} />
            </button>
            <button
              type="button"
              className="btn btn-danger-outline"
              onClick={() => onDelete?.(product.product_id)}
              aria-label={`Delete ${product.product_name}`}
            >
              <Trash2 size={15} />
            </button>
          </>
        )}
      </div>
    </article>
  );
}
