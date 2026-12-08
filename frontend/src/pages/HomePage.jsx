import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  BookOpen,
  Camera,
  CheckCircle2,
  Languages,
  Leaf,
  ShieldCheck,
  Sprout,
  TrendingUp,
} from "lucide-react";
import AgriculturalIllustration from "../components/AgriculturalIllustration";
import BrandLogo from "../components/BrandLogo";
import { useLanguage } from "../context/LanguageContext";
import { getDashboardStats } from "../services/api";

export default function HomePage() {
  const navigate = useNavigate();
  const { language, t } = useLanguage();
  const isTe = language === "te";

  const [stats, setStats] = useState(null);

  useEffect(() => {
    let mounted = true;
    getDashboardStats()
      .then((res) => {
        if (mounted) setStats(res);
      })
      .catch(() => {
        if (mounted) setStats(null);
      });
    return () => {
      mounted = false;
    };
  }, []);

  const featureIcons = [
    <Camera size={24} key="cam" />,
    <Languages size={24} key="lang" />,
    <ShieldCheck size={24} key="shield" />,
  ];

  const benefits = isTe
    ? [
        {
          title: "నష్టం రాకముందే గుర్తింపు",
          desc: "ఆకు మచ్చలను ప్రారంభ దశలోనే గుర్తించి పంట దిగుబడిని కాపాడుకోండి.",
        },
        {
          title: "అనవసర ఖర్చు తగ్గింపు",
          desc: "సరైన వ్యాధిని తెలుసుకోవడం ద్వారా అనవసర పురుగుమందుల ఖర్చును తగ్గించవచ్చు.",
        },
        {
          title: "సులభమైన తెలుగు మార్గదర్శకం",
          desc: "ప్రతి రైతుకు అర్థమయ్యేలా వ్యాధి లక్షణాలు, నివారణ మరియు ఎరువుల సూచనలు.",
        },
        {
          title: "పరీక్షల చరిత్ర భద్రత",
          desc: "గత పంట తనిఖీలను మరియు PDF రిపోర్టులను ఎప్పుడైనా తిరిగి చూడవచ్చు.",
        },
      ]
    : [
        {
          title: "Early Detection Protects Yield",
          desc: "Spot leaf infections early before they spread across your entire field.",
        },
        {
          title: "Lower Input Costs",
          desc: "Avoid unnecessary spraying by identifying whether a leaf is healthy or diseased first.",
        },
        {
          title: "Farmer-Friendly Guidance",
          desc: "Simple, jargon-free advice in local languages with safe organic and cultural steps.",
        },
        {
          title: "Persistent Farm Records",
          desc: "Keep every past check saved in your farm history and export downloadable PDF reports.",
        },
      ];

  return (
    <div>
      {/* Hero Section */}
      <section className="hero">
        <div>
          <div style={{ marginBottom: "14px" }}>
            <BrandLogo variant="full" showTagline size={42} />
          </div>
          <span className="hero-badge">
            <Sprout size={18} />
            {t.home.badge}
          </span>
          <h1>{t.home.title}</h1>
          <p>{t.home.welcome}</p>
          <div className="hero-actions">
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => navigate("/detect")}
            >
              <Camera size={20} />
              <span>{t.home.startBtn}</span>
              <ArrowRight size={18} />
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => navigate("/advisory")}
            >
              <BookOpen size={20} />
              <span>{t.home.advisoryBtn}</span>
            </button>
          </div>
        </div>
        <div>
          <AgriculturalIllustration />
        </div>
      </section>

      {/* Live Statistics Dashboard */}
      <h2 className="section-title">
        {isTe ? "లైవ్ ఫామ్ & AI డాష్‌బోర్డ్" : "Live Farm & AI Statistics"}
      </h2>
      <section className="stats-grid">
        <article className="stat-card card">
          <div className="stat-icon">
            <Activity size={22} />
          </div>
          <div>
            <div className="stat-value">{stats ? stats.total_scans : "—"}</div>
            <div className="stat-label">
              {isTe ? "మొత్తం ఆకు పరీక్షలు" : "Total Leaf Scans"}
            </div>
          </div>
        </article>

        <article className="stat-card card">
          <div className="stat-icon">
            <CheckCircle2 size={22} />
          </div>
          <div>
            <div className="stat-value">{stats ? stats.healthy_count : "—"}</div>
            <div className="stat-label">
              {isTe ? "ఆరోగ్యకరమైన పంటలు" : "Healthy Detections"}
            </div>
          </div>
        </article>

        <article className="stat-card card">
          <div className="stat-icon">
            <Leaf size={22} />
          </div>
          <div>
            <div className="stat-value">{stats ? stats.supported_crops : 6}</div>
            <div className="stat-label">
              {isTe ? "మద్దతు ఉన్న పంటలు" : "Supported Crops"}
            </div>
          </div>
        </article>

        <article className="stat-card card">
          <div className="stat-icon">
            <TrendingUp size={22} />
          </div>
          <div>
            <div className="stat-value">{stats ? stats.supported_classes : 27}</div>
            <div className="stat-label">
              {isTe ? "గుర్తించే వ్యాధి రకాలు" : "Disease Classes Covered"}
            </div>
          </div>
        </article>
      </section>

      {/* Main Features */}
      <h2 className="section-title">{t.home.featuresTitle}</h2>
      <section className="grid-3">
        {t.home.features.map((item, idx) => (
          <article className="card" key={item.title}>
            <div className="feature-icon" aria-hidden="true">
              {featureIcons[idx]}
            </div>
            <h3 style={{ margin: "0 0 8px", color: "var(--heading-color)" }}>
              {item.title}
            </h3>
            <p style={{ margin: 0, color: "var(--text-muted)" }}>{item.desc}</p>
          </article>
        ))}
      </section>

      {/* How It Works */}
      <h2 className="section-title">{t.home.howTitle}</h2>
      <section className="grid-3">
        {t.home.steps.map((step, idx) => (
          <article className="card" key={step.title}>
            <div className="step-number">{idx + 1}</div>
            <h3 style={{ margin: "0 0 8px", color: "var(--heading-color)" }}>
              {step.title}
            </h3>
            <p style={{ margin: 0, color: "var(--text-muted)" }}>{step.desc}</p>
          </article>
        ))}
      </section>

      {/* Benefits for Farmers */}
      <h2 className="section-title">
        {isTe ? "రైతులకు ముఖ్య ప్రయోజనాలు" : "Benefits for Farmers"}
      </h2>
      <section className="grid-2">
        {benefits.map((b) => (
          <article className="card" key={b.title}>
            <h3 style={{ margin: "0 0 8px", color: "var(--heading-color)" }}>
              {b.title}
            </h3>
            <p style={{ margin: 0, color: "var(--text-muted)" }}>{b.desc}</p>
          </article>
        ))}
      </section>

      {/* Supported Crops */}
      <h2 className="section-title">{t.home.agriTitle}</h2>
      <section className="card">
        <p style={{ marginTop: 0, color: "var(--text-muted)" }}>{t.home.agriIntro}</p>
        <div className="crop-chips">
          {t.home.crops.map((crop) => (
            <span className="crop-chip" key={crop}>
              <CheckCircle2
                size={16}
                style={{ verticalAlign: "text-bottom", marginRight: "6px" }}
              />
              {crop}
            </span>
          ))}
        </div>
      </section>
    </div>
  );
}
