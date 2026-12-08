import React, { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  AlertTriangle,
  ArrowLeft,
  CheckCircle2,
  ExternalLink,
  ImageOff,
  ShieldAlert,
} from "lucide-react";
import LoadingSpinner from "../components/LoadingSpinner";
import { buildProductImageUrl, getProductById } from "../services/api";

export default function ProductDetailPage() {
  const { productId } = useParams();
  const navigate = useNavigate();

  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [imgError, setImgError] = useState(false);

  useEffect(() => {
    let active = true;
    setLoading(true);
    getProductById(productId)
      .then((res) => {
        if (active) setProduct(res);
      })
      .catch((err) => {
        if (active) setError(err.message || "Product not found.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [productId]);

  if (loading) {
    return <LoadingSpinner title="Loading product details..." />;
  }

  if (error || !product) {
    return (
      <div className="card" style={{ maxWidth: "660px", margin: "20px auto" }}>
        <div className="alert alert-danger">
          <AlertTriangle size={22} />
          <span>{error || "Product not found."}</span>
        </div>
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate("/products")}
        >
          <ArrowLeft size={18} />
          <span>Back to Products</span>
        </button>
      </div>
    );
  }

  const imageSrc = buildProductImageUrl(product.image_url);
  const showPhoto = Boolean(imageSrc) && !imgError;

  return (
    <div style={{ maxWidth: "980px", margin: "0 auto" }}>
      <button
        type="button"
        className="btn btn-secondary"
        style={{ marginBottom: "18px" }}
        onClick={() => navigate("/products")}
      >
        <ArrowLeft size={18} />
        <span>Back to Products</span>
      </button>

      <section className="card grid-2" style={{ alignItems: "start" }}>
        <div>
          {showPhoto ? (
            <img
              src={imageSrc}
              alt={`${product.brand} ${product.product_name}`}
              className="preview-frame"
              onError={() => setImgError(true)}
            />
          ) : (
            <div
              className="product-thumb-fallback"
              style={{ height: "280px" }}
            >
              <ImageOff size={44} />
              <span>Verified product photo not provided yet</span>
            </div>
          )}
        </div>

        <div>
          <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", marginBottom: "10px" }}>
            <span className="category-badge">{product.category}</span>
            {product.verification_status === "verified" && (
              <span className="verified-badge">
                <CheckCircle2 size={14} /> Verified Catalogue
              </span>
            )}
            {product.pack_size && (
              <span className="pack-badge">{product.pack_size}</span>
            )}
          </div>

          <h1 style={{ margin: "0 0 6px", color: "var(--heading-color)" }}>
            {product.product_name}
          </h1>
          <p style={{ margin: "0 0 12px", color: "var(--text-muted)", fontWeight: 600 }}>
            Brand: {product.brand} | Manufacturer: {product.manufacturer}
          </p>

          {/* Price Block */}
          <div className="price-row" style={{ marginBottom: "4px" }}>
            <span className="price-inr" style={{ fontSize: "1.6rem" }}>
              {product.price_formatted}
            </span>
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
          <p style={{ margin: "0 0 14px", fontSize: "0.84rem", color: "var(--text-muted)" }}>
            Last price verified: {product.last_price_updated} | Source: {product.info_source}
          </p>

          <p style={{ margin: "0 0 16px" }}>{product.description}</p>

          <div className="sub-panel">
            <p style={{ margin: "0 0 8px" }}>
              <strong>Ingredients:</strong> {product.ingredients}
            </p>
            <p style={{ margin: "0 0 8px" }}>
              <strong>Supported Crops:</strong> {(product.supported_crops || []).join(", ")}
            </p>
            <p style={{ margin: 0 }}>
              <strong>Target Diseases:</strong>{" "}
              {(product.target_diseases || [])
                .map((d) => d.replace("___", " - ").replaceAll("_", " "))
                .join(", ")}
            </p>
          </div>

          {product.purchase_url && (
            <a
              href={product.purchase_url}
              target="_blank"
              rel="noopener noreferrer"
              className="btn btn-primary"
              style={{ marginTop: "16px" }}
            >
              <span>Buy Now (Verified Seller)</span>
              <ExternalLink size={18} />
            </a>
          )}
        </div>
      </section>

      <section className="grid-2" style={{ marginTop: "20px" }}>
        <article className="card">
          <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
            Application Instructions (Product Label)
          </h3>
          <p style={{ marginBottom: 0 }}>{product.application_instructions}</p>
        </article>

        <article className="card">
          <h3 style={{ marginTop: 0, color: "var(--warn-text)" }}>
            Safety Information &amp; Precautions
          </h3>
          <p style={{ marginBottom: 0 }}>{product.safety_information}</p>
        </article>
      </section>

      <div className="alert alert-warning" style={{ marginTop: "20px" }}>
        <ShieldAlert size={22} />
        <span>
          Respect Indian agricultural regulations and always follow label safety
          instructions. Never apply unverified chemical dosages. Consult a local agricultural
          officer or KVK specialist before purchasing or spraying.
        </span>
      </div>
    </div>
  );
}
