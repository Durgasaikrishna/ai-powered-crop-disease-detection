import React, { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import {
  AlertTriangle,
  Droplets,
  FlaskConical,
  Leaf,
  Search,
  ShieldAlert,
  Sprout,
} from "lucide-react";
import LoadingSpinner from "../components/LoadingSpinner";
import { useLanguage } from "../context/LanguageContext";
import { getDiseaseAdvisory, getGeneralAdvisory } from "../services/api";

export default function AdvisoryPage() {
  const [searchParams] = useSearchParams();
  const { language, t } = useLanguage();
  const isTe = language === "te";

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [activeTab, setActiveTab] = useState("diseases");
  const [selectedCrop, setSelectedCrop] = useState("Tomato");
  const [selectedDisease, setSelectedDisease] = useState(null);
  const [diseaseSearch, setDiseaseSearch] = useState("");
  const [cropFilter, setCropFilter] = useState("All");

  useEffect(() => {
    let mounted = true;
    getGeneralAdvisory()
      .then((res) => {
        if (!mounted) return;
        setData(res);
        const cropNames = Object.keys(res.crops || {});
        if (cropNames.length > 0) setSelectedCrop(cropNames[0]);

        const diseaseParam = searchParams.get("disease");
        const initialKey =
          diseaseParam || res.supported_diseases?.[0]?.disease_key || "";
        if (initialKey) {
          getDiseaseAdvisory(initialKey)
            .then((detail) => {
              if (mounted) setSelectedDisease(detail);
            })
            .catch(() => {});
        }
      })
      .catch(() => {
        if (mounted) setError(t.advisory.error);
      })
      .finally(() => {
        if (mounted) setLoading(false);
      });

    return () => {
      mounted = false;
    };
  }, [t.advisory.error, searchParams]);

  const handleSelectDisease = async (diseaseKey) => {
    try {
      const detail = await getDiseaseAdvisory(diseaseKey);
      setSelectedDisease(detail);
    } catch {
      setSelectedDisease(null);
    }
  };

  const filteredDiseases = useMemo(() => {
    const list = data?.supported_diseases || [];
    return list.filter((item) => {
      const matchesCrop = cropFilter === "All" || item.crop_name === cropFilter;
      const q = diseaseSearch.trim().toLowerCase();
      const matchesSearch =
        !q ||
        item.crop_name.toLowerCase().includes(q) ||
        item.disease_name.toLowerCase().includes(q) ||
        (item.crop_name_te || "").toLowerCase().includes(q) ||
        (item.disease_name_te || "").toLowerCase().includes(q);
      return matchesCrop && matchesSearch;
    });
  }, [data, cropFilter, diseaseSearch]);

  if (loading) {
    return <LoadingSpinner title={t.advisory.loading} />;
  }

  if (error || !data) {
    return (
      <div className="alert alert-danger">
        <AlertTriangle size={22} />
        <span>{error || t.advisory.error}</span>
      </div>
    );
  }

  const cropEntries = Object.entries(data.crops || {});
  const activeCropInfo = data.crops?.[selectedCrop];
  const general = data.general_recommendations || {};

  return (
    <div>
      <h1 style={{ color: "var(--heading-color)", marginBottom: "8px" }}>
        {t.advisory.title}
      </h1>
      <p style={{ color: "var(--text-muted)", marginTop: 0 }}>{t.advisory.subtitle}</p>

      <div className="tab-row">
        <button
          type="button"
          className={`tab-btn ${activeTab === "diseases" ? "active" : ""}`}
          onClick={() => setActiveTab("diseases")}
        >
          {t.advisory.diseasesTab}
        </button>
        <button
          type="button"
          className={`tab-btn ${activeTab === "crops" ? "active" : ""}`}
          onClick={() => setActiveTab("crops")}
        >
          {t.advisory.cropCareTab}
        </button>
        <button
          type="button"
          className={`tab-btn ${activeTab === "general" ? "active" : ""}`}
          onClick={() => setActiveTab("general")}
        >
          {t.advisory.generalTab}
        </button>
      </div>

      {activeTab === "diseases" && (
        <section>
          <div className="filter-bar card" style={{ marginBottom: "18px" }}>
            <div className="input-with-icon" style={{ flex: 1 }}>
              <Search size={18} className="input-icon-left" />
              <input
                type="text"
                className="form-input with-left-icon"
                placeholder={
                  isTe
                    ? "పంట లేదా వ్యాధి పేరుతో వెతకండి..."
                    : "Search by crop or disease name..."
                }
                value={diseaseSearch}
                onChange={(e) => setDiseaseSearch(e.target.value)}
              />
            </div>

            <select
              aria-label="Filter by crop"
              className="form-input"
              style={{ maxWidth: "220px" }}
              value={cropFilter}
              onChange={(e) => setCropFilter(e.target.value)}
            >
              <option value="All">{isTe ? "అన్ని పంటలు" : "All Crops"}</option>
              {cropEntries.map(([key, info]) => (
                <option key={key} value={key}>
                  {isTe ? info.name_te : info.name}
                </option>
              ))}
            </select>
          </div>

          <p style={{ color: "var(--text-muted)" }}>{t.advisory.selectDiseasePrompt}</p>
          <div className="tab-row">
            {filteredDiseases.map((item) => (
              <button
                type="button"
                key={item.disease_key}
                className={`tab-btn ${
                  selectedDisease?.disease_key === item.disease_key ? "active" : ""
                }`}
                onClick={() => handleSelectDisease(item.disease_key)}
              >
                {isTe
                  ? `${item.crop_name_te} - ${item.disease_name_te}`
                  : `${item.crop_name} - ${item.disease_name}`}
              </button>
            ))}
          </div>

          {selectedDisease && (
            <div className="card">
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  flexWrap: "wrap",
                  gap: "10px",
                }}
              >
                <h2 style={{ margin: 0, color: "var(--heading-color)" }}>
                  {isTe
                    ? `${selectedDisease.crop_name_te}: ${selectedDisease.disease_name_te}`
                    : `${selectedDisease.crop_name}: ${selectedDisease.disease_name}`}
                </h2>
                <span
                  className={`status-badge ${
                    selectedDisease.is_healthy ? "status-healthy" : "status-infected"
                  }`}
                >
                  {isTe ? selectedDisease.category_te : selectedDisease.category}
                </span>
              </div>

              <p style={{ fontSize: "1.04rem", marginTop: "12px" }}>
                {isTe ? selectedDisease.summary.te : selectedDisease.summary.en}
              </p>

              <div className="grid-2" style={{ marginTop: "16px" }}>
                <article className="sub-panel">
                  <h4 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                    {t.results.symptomsTitle}
                  </h4>
                  <ul className="list-clean">
                    {(isTe
                      ? selectedDisease.symptoms.te
                      : selectedDisease.symptoms.en
                    ).map((s) => (
                      <li key={s}>{s}</li>
                    ))}
                  </ul>
                </article>

                {selectedDisease.causes && (
                  <article className="sub-panel">
                    <h4 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                      {isTe ? "వ్యాధి కారణాలు" : "Causes"}
                    </h4>
                    <ul className="list-clean">
                      {(isTe
                        ? selectedDisease.causes.te
                        : selectedDisease.causes.en
                      ).map((c) => (
                        <li key={c}>{c}</li>
                      ))}
                    </ul>
                  </article>
                )}

                <article className="sub-panel">
                  <h4 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                    {isTe ? "సేంద్రియ & ప్రాథమిక చికిత్స" : "Organic & Cultural Treatment"}
                  </h4>
                  <ul className="list-clean">
                    {(isTe
                      ? (selectedDisease.organic_treatments?.te ||
                          selectedDisease.treatments.te)
                      : (selectedDisease.organic_treatments?.en ||
                          selectedDisease.treatments.en)
                    ).map((tr) => (
                      <li key={tr}>{tr}</li>
                    ))}
                  </ul>
                </article>

                {selectedDisease.chemical_options && (
                  <article className="sub-panel">
                    <h4 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                      <FlaskConical
                        size={17}
                        style={{ verticalAlign: "text-bottom", marginRight: "6px" }}
                      />
                      {isTe
                        ? "రసాయన నివారణ (అధికారి సలహాతో)"
                        : "Chemical Options (Officer Guided)"}
                    </h4>
                    <ul className="list-clean">
                      {(isTe
                        ? selectedDisease.chemical_options.te
                        : selectedDisease.chemical_options.en
                      ).map((ch) => (
                        <li key={ch}>{ch}</li>
                      ))}
                    </ul>
                  </article>
                )}

                <article className="sub-panel">
                  <h4 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                    {t.results.preventionTitle}
                  </h4>
                  <ul className="list-clean">
                    {(isTe
                      ? selectedDisease.prevention.te
                      : selectedDisease.prevention.en
                    ).map((p) => (
                      <li key={p}>{p}</li>
                    ))}
                  </ul>
                </article>

                {selectedDisease.fertilizer_irrigation && (
                  <article className="sub-panel">
                    <h4 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                      <Droplets
                        size={17}
                        style={{ verticalAlign: "text-bottom", marginRight: "6px" }}
                      />
                      {isTe
                        ? "ఎరువులు & నీటి యాజమాన్యం"
                        : "Fertilizer & Irrigation Guidance"}
                    </h4>
                    <ul className="list-clean">
                      {(isTe
                        ? selectedDisease.fertilizer_irrigation.te
                        : selectedDisease.fertilizer_irrigation.en
                      ).map((fi) => (
                        <li key={fi}>{fi}</li>
                      ))}
                    </ul>
                  </article>
                )}
              </div>
            </div>
          )}
        </section>
      )}

      {activeTab === "crops" && (
        <section>
          <div className="tab-row">
            {cropEntries.map(([key, info]) => (
              <button
                type="button"
                key={key}
                className={`tab-btn ${selectedCrop === key ? "active" : ""}`}
                onClick={() => setSelectedCrop(key)}
              >
                {isTe ? info.name_te : info.name}
              </button>
            ))}
          </div>

          {activeCropInfo && (
            <div className="grid-2">
              <article className="card">
                <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                  <Sprout
                    size={20}
                    style={{ verticalAlign: "text-bottom", marginRight: "8px" }}
                  />
                  {t.advisory.climateLabel}
                </h3>
                <p>
                  {isTe ? activeCropInfo.ideal_climate_te : activeCropInfo.ideal_climate}
                </p>

                <h3 style={{ color: "var(--heading-color)" }}>{t.advisory.careLabel}</h3>
                <ul className="list-clean">
                  {(isTe ? activeCropInfo.crop_care_te : activeCropInfo.crop_care).map(
                    (tip) => (
                      <li key={tip}>{tip}</li>
                    )
                  )}
                </ul>
              </article>

              <article className="card">
                <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
                  <Droplets
                    size={20}
                    style={{ verticalAlign: "text-bottom", marginRight: "8px" }}
                  />
                  {t.advisory.waterLabel}
                </h3>
                <p>
                  {isTe
                    ? activeCropInfo.water_management_te
                    : activeCropInfo.water_management}
                </p>

                <h3 style={{ color: "var(--heading-color)" }}>
                  <Leaf
                    size={20}
                    style={{ verticalAlign: "text-bottom", marginRight: "8px" }}
                  />
                  {t.advisory.fertilizerLabel}
                </h3>
                <p style={{ marginBottom: 0 }}>
                  {isTe
                    ? activeCropInfo.fertilizer_guidance_te
                    : activeCropInfo.fertilizer_guidance}
                </p>
              </article>
            </div>
          )}
        </section>
      )}

      {activeTab === "general" && (
        <section className="grid-3">
          <article className="card">
            <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
              {t.advisory.generalPreventionTitle}
            </h3>
            <ul className="list-clean">
              {(general.prevention_tips?.[isTe ? "te" : "en"] || []).map((tip) => (
                <li key={tip}>{tip}</li>
              ))}
            </ul>
          </article>

          <article className="card">
            <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
              {t.advisory.generalWaterTitle}
            </h3>
            <ul className="list-clean">
              {(general.water_management_tips?.[isTe ? "te" : "en"] || []).map((tip) => (
                <li key={tip}>{tip}</li>
              ))}
            </ul>
          </article>

          <article className="card">
            <h3 style={{ marginTop: 0, color: "var(--heading-color)" }}>
              {t.advisory.generalFertilizerTitle}
            </h3>
            <ul className="list-clean">
              {(general.fertilizer_tips?.[isTe ? "te" : "en"] || []).map((tip) => (
                <li key={tip}>{tip}</li>
              ))}
            </ul>
          </article>
        </section>
      )}

      <div className="alert alert-warning" style={{ marginTop: "24px" }}>
        <ShieldAlert size={22} />
        <div>
          <strong>{t.results.warningTitle}</strong>
          <p style={{ margin: "4px 0 0" }}>
            {isTe ? data.disclaimer?.te : data.disclaimer?.en}
          </p>
        </div>
      </div>
    </div>
  );
}
