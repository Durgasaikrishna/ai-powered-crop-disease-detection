import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { AlertTriangle, ArrowRight, ShieldAlert, ShoppingBag } from "lucide-react";
import { useLanguage } from "../context/LanguageContext";
import { postRecommendations } from "../services/api";
import ProductCard from "./ProductCard";

export default function RecommendedProductsSection({
  cropName,
  diseaseKey,
  diseaseName,
  confidence,
  isUncertain,
}) {
  const navigate = useNavigate();
  const { language } = useLanguage();
  const isTe = language === "te";

  const [severity, setSeverity] = useState("");
  const [region, setRegion] = useState("");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!diseaseKey || isUncertain) return;
    let active = true;
    setLoading(true);
    postRecommendations({
      crop_name: cropName,
      disease: diseaseKey,
      confidence: confidence ?? null,
      severity: severity || null,
      region: region.trim() || null,
    })
      .then((res) => {
        if (active) setData(res);
      })
      .catch(() => {
        if (active) setData(null);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [cropName, diseaseKey, confidence, isUncertain, severity, region]);

  if (isUncertain) {
    return null;
  }

  return (
    <section className="card" style={{ marginTop: "22px" }}>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "12px",
          marginBottom: "14px",
        }}
      >
        <div>
          <h2 style={{ margin: 0, color: "var(--heading-color)" }}>
            <ShoppingBag
              size={22}
              style={{ verticalAlign: "text-bottom", marginRight: "8px" }}
            />
            {isTe
              ? "మీ మొక్క కోసం సిఫారసు చేసిన ఉత్పత్తులు"
              : "Recommended Products for Your Plant"}
          </h2>
          <p style={{ margin: "4px 0 0", color: "var(--text-muted)", fontSize: "0.92rem" }}>
            {isTe
              ? `${cropName} (${diseaseName}) కు సరిపోయే ధృవీకరించబడిన ఉత్పత్తులు`
              : `Compatible verified products for ${cropName} — ${diseaseName}`}
          </p>
        </div>

        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate("/products")}
        >
          <span>{isTe ? "అన్ని ఉత్పత్తులు చూడండి" : "Explore All Products"}</span>
          <ArrowRight size={17} />
        </button>
      </div>

      {/* Optional severity & region refinement */}
      <div className="filter-bar sub-panel" style={{ marginBottom: "16px" }}>
        <select
          aria-label="Infection severity"
          className="form-input"
          style={{ maxWidth: "200px" }}
          value={severity}
          onChange={(e) => setSeverity(e.target.value)}
        >
          <option value="">{isTe ? "తీవ్రత: అన్నీ" : "Severity: Any"}</option>
          <option value="mild">{isTe ? "స్వల్పం (Mild)" : "Mild"}</option>
          <option value="moderate">{isTe ? "మధ్యస్థం (Moderate)" : "Moderate"}</option>
          <option value="severe">{isTe ? "తీవ్రం (Severe)" : "Severe"}</option>
        </select>

        <input
          type="text"
          className="form-input"
          style={{ maxWidth: "240px" }}
          placeholder={isTe ? "ప్రాంతం / రాష్ట్రం (ఐచ్ఛికం)" : "Region / State (optional)"}
          value={region}
          onChange={(e) => setRegion(e.target.value)}
        />
      </div>

      {data?.low_confidence_warning && (
        <div className="alert alert-warning">
          <AlertTriangle size={20} />
          <span>{data.low_confidence_warning}</span>
        </div>
      )}

      {loading ? (
        <p style={{ color: "var(--text-muted)" }}>
          {isTe ? "సిఫారసులు లోడ్ అవుతున్నాయి..." : "Checking compatible products..."}
        </p>
      ) : data?.products?.length > 0 ? (
        <div className="products-grid">
          {data.products.map((prod) => (
            <ProductCard key={prod.product_id} product={prod} />
          ))}
        </div>
      ) : (
        <div className="alert alert-warning">
          <AlertTriangle size={20} />
          <div>
            <strong>
              {isTe
                ? "ఈ వ్యాధికి సరిపోయే ధృవీకరించబడిన ఉత్పత్తులు ప్రస్తుతం జాబితాలో లేవు."
                : "No verified compatible products are currently listed for this disease."}
            </strong>
          </div>
        </div>
      )}

      {data?.disclaimer && (
        <div className="alert alert-warning" style={{ marginTop: "16px", marginBottom: 0 }}>
          <ShieldAlert size={20} />
          <span>{data.disclaimer}</span>
        </div>
      )}
    </section>
  );
}
