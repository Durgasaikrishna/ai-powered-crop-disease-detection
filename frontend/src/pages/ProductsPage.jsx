import React, { useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  Plus,
  Search,
  ShieldAlert,
  ShoppingBag,
  Upload,
  X,
} from "lucide-react";
import EmptyStateIllustration from "../assets/EmptyStateIllustration";
import LoadingSpinner from "../components/LoadingSpinner";
import ProductCard from "../components/ProductCard";
import { useLanguage } from "../context/LanguageContext";
import {
  createProduct,
  deleteProduct,
  getProducts,
  searchProducts,
  updateProduct,
  uploadProductPhoto,
} from "../services/api";

const CATEGORIES = [
  "Organic Fertilizers",
  "Chemical Fertilizers",
  "Bio-Fertilizers",
  "Bio-Pesticides",
  "Fungicides",
  "Insecticides",
  "Plant Growth Promoters",
  "Soil Health Products",
  "Crop Protection Products",
];

const CROPS = ["Tomato", "Potato", "Corn", "Rice", "Apple", "Grape"];

const EMPTY_FORM = {
  product_name: "",
  brand: "",
  category: CATEGORIES[0],
  price: "",
  original_price: "",
  pack_size: "",
  description: "",
  ingredients: "",
  supported_crops: "Tomato",
  target_diseases: "Tomato___Early_blight",
  treatment_type: "organic",
  application_instructions: "",
  safety_information: "",
  manufacturer: "",
  info_source: "Admin Verified Catalogue",
  purchase_url: "",
  last_price_updated: new Date().toISOString().slice(0, 10),
  image_url: "",
  is_featured: false,
  is_popular: false,
};

export default function ProductsPage() {
  const { language } = useLanguage();
  const isTe = language === "te";

  const [allProducts, setAllProducts] = useState([]);
  const [filteredProducts, setFilteredProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [selectedCategory, setSelectedCategory] = useState("all");
  const [selectedCrop, setSelectedCrop] = useState("all");
  const [selectedDisease, setSelectedDisease] = useState("all");
  const [sortOrder, setSortOrder] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [recommendedCropTab, setRecommendedCropTab] = useState("Tomato");

  const [modalOpen, setModalOpen] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formState, setFormState] = useState(EMPTY_FORM);
  const [photoFile, setPhotoFile] = useState(null);
  const [saving, setSaving] = useState(false);

  const hasActiveFilter =
    selectedCategory !== "all" ||
    selectedCrop !== "all" ||
    selectedDisease !== "all" ||
    Boolean(sortOrder) ||
    Boolean(searchQuery.trim());

  const fetchCatalogue = async () => {
    setLoading(true);
    setError("");
    try {
      const baseRes = await getProducts();
      setAllProducts(baseRes.products || []);

      if (hasActiveFilter) {
        const filteredRes = await searchProducts({
          q: searchQuery.trim(),
          category: selectedCategory,
          crop: selectedCrop,
          disease: selectedDisease,
          sort: sortOrder,
        });
        setFilteredProducts(filteredRes.products || []);
      } else {
        setFilteredProducts(baseRes.products || []);
      }
    } catch (err) {
      setError(err.message || "Could not load products.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCatalogue();
  }, [selectedCategory, selectedCrop, selectedDisease, sortOrder]);

  const diseaseFilterOptions = useMemo(() => {
    const set = new Set();
    allProducts.forEach((p) => (p.target_diseases || []).forEach((d) => set.add(d)));
    return Array.from(set).sort();
  }, [allProducts]);

  const featuredProducts = useMemo(
    () => allProducts.filter((p) => p.is_featured),
    [allProducts]
  );
  const organicProducts = useMemo(
    () => allProducts.filter((p) => p.treatment_type === "organic" || p.treatment_type === "biological"),
    [allProducts]
  );
  const fertilizerProducts = useMemo(
    () =>
      allProducts.filter((p) =>
        [
          "Organic Fertilizers",
          "Chemical Fertilizers",
          "Bio-Fertilizers",
          "Soil Health Products",
          "Plant Growth Promoters",
        ].includes(p.category)
      ),
    [allProducts]
  );
  const diseaseManagementProducts = useMemo(
    () =>
      allProducts.filter((p) =>
        [
          "Fungicides",
          "Bio-Pesticides",
          "Insecticides",
          "Crop Protection Products",
        ].includes(p.category)
      ),
    [allProducts]
  );
  const cropRecommendedProducts = useMemo(
    () =>
      allProducts.filter((p) =>
        (p.supported_crops || []).some(
          (c) => c.toLowerCase() === recommendedCropTab.toLowerCase()
        )
      ),
    [allProducts, recommendedCropTab]
  );
  const popularProducts = useMemo(
    () => allProducts.filter((p) => p.is_popular),
    [allProducts]
  );

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchCatalogue();
  };

  const openAddModal = () => {
    setEditingId(null);
    setFormState(EMPTY_FORM);
    setPhotoFile(null);
    setModalOpen(true);
  };

  const openEditModal = (prod) => {
    setEditingId(prod.product_id);
    setPhotoFile(null);
    setFormState({
      product_name: prod.product_name,
      brand: prod.brand,
      category: prod.category,
      price: prod.price !== null && prod.price !== undefined ? String(prod.price) : "",
      original_price:
        prod.original_price !== null && prod.original_price !== undefined
          ? String(prod.original_price)
          : "",
      pack_size: prod.pack_size || "",
      description: prod.description,
      ingredients: prod.ingredients,
      supported_crops: (prod.supported_crops || []).join(", "),
      target_diseases: (prod.target_diseases || []).join(", "),
      treatment_type: prod.treatment_type || "organic",
      application_instructions: prod.application_instructions,
      safety_information: prod.safety_information,
      manufacturer: prod.manufacturer,
      info_source: prod.info_source || "Admin Verified Catalogue",
      purchase_url: prod.purchase_url || "",
      last_price_updated:
        prod.last_price_updated || new Date().toISOString().slice(0, 10),
      image_url: prod.image_url || "",
      is_featured: Boolean(prod.is_featured),
      is_popular: Boolean(prod.is_popular),
    });
    setModalOpen(true);
  };

  const handleSaveProduct = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError("");
    const splitCsv = (str) =>
      str
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);

    const payload = {
      product_name: formState.product_name,
      brand: formState.brand,
      category: formState.category,
      price: formState.price !== "" ? Number(formState.price) : null,
      original_price:
        formState.original_price !== "" ? Number(formState.original_price) : null,
      currency: "INR",
      pack_size: formState.pack_size,
      description: formState.description,
      ingredients: formState.ingredients,
      supported_crops: splitCsv(formState.supported_crops),
      target_diseases: splitCsv(formState.target_diseases),
      treatment_type: formState.treatment_type,
      application_instructions: formState.application_instructions,
      safety_information: formState.safety_information,
      manufacturer: formState.manufacturer,
      info_source: formState.info_source,
      purchase_url: formState.purchase_url || null,
      last_price_updated: formState.last_price_updated,
      image_url: formState.image_url,
      verification_status: "verified",
      is_featured: formState.is_featured,
      is_popular: formState.is_popular,
    };

    try {
      let saved;
      if (editingId) {
        saved = await updateProduct(editingId, payload);
        setNotice("Product updated successfully.");
      } else {
        saved = await createProduct(payload);
        setNotice("Verified product added successfully.");
      }

      if (photoFile && saved?.product_id) {
        await uploadProductPhoto(saved.product_id, photoFile);
      }

      setModalOpen(false);
      await fetchCatalogue();
    } catch (err) {
      setError(err.message || "Could not save product.");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm(`Remove product #${id} from catalogue?`)) return;
    try {
      await deleteProduct(id);
      setNotice(`Removed product #${id}.`);
      await fetchCatalogue();
    } catch (err) {
      setError(err.message || "Could not delete product.");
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
            <ShoppingBag
              size={28}
              style={{ verticalAlign: "text-bottom", marginRight: "8px" }}
            />
            {isTe
              ? "KisanLeaf AI వ్యవసాయ ఉత్పత్తుల స్టోర్"
              : "Agricultural Products & Smart Recommendations"}
          </h1>
          <p style={{ color: "var(--text-muted)", margin: 0 }}>
            {isTe
              ? "ధృవీకరించబడిన ధరలు (₹), ప్యాక్ పరిమాణం మరియు పంట వ్యాధుల ఆధారంగా ఉత్పత్తులు."
              : "Verified Indian agricultural products with INR (₹) pricing, pack sizes, ingredients, and purchase links."}
          </p>
        </div>

        <button type="button" className="btn btn-primary" onClick={openAddModal}>
          <Plus size={18} />
          <span>{isTe ? "కొత్త ఉత్పత్తిని జోడించు" : "Add Verified Product"}</span>
        </button>
      </div>

      {notice && (
        <div className="alert alert-success">
          <CheckCircle2 size={20} />
          <span>{notice}</span>
        </div>
      )}

      {error && (
        <div className="alert alert-danger">
          <AlertTriangle size={20} />
          <span>{error}</span>
        </div>
      )}

      {/* 9 Category Filter Tabs */}
      <div className="tab-row">
        <button
          type="button"
          className={`tab-btn ${selectedCategory === "all" ? "active" : ""}`}
          onClick={() => setSelectedCategory("all")}
        >
          All Categories
        </button>
        {CATEGORIES.map((cat) => (
          <button
            type="button"
            key={cat}
            className={`tab-btn ${selectedCategory === cat ? "active" : ""}`}
            onClick={() => setSelectedCategory(cat)}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Search, Crop, Disease & Price Sort Controls */}
      <form className="filter-bar card" style={{ marginBottom: "24px" }} onSubmit={handleSearchSubmit}>
        <div className="input-with-icon" style={{ flex: 1, minWidth: "210px" }}>
          <Search size={18} className="input-icon-left" />
          <input
            type="text"
            className="form-input with-left-icon"
            placeholder="Search by product name, brand, or ingredient..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
        </div>

        <select
          aria-label="Filter by crop"
          className="form-input"
          style={{ maxWidth: "160px" }}
          value={selectedCrop}
          onChange={(e) => setSelectedCrop(e.target.value)}
        >
          <option value="all">All Crops</option>
          {CROPS.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>

        <select
          aria-label="Filter by disease"
          className="form-input"
          style={{ maxWidth: "220px" }}
          value={selectedDisease}
          onChange={(e) => setSelectedDisease(e.target.value)}
        >
          <option value="all">All Diseases</option>
          {diseaseFilterOptions.map((d) => (
            <option key={d} value={d}>
              {d.replace("___", " - ").replaceAll("_", " ")}
            </option>
          ))}
        </select>

        <select
          aria-label="Sort by price"
          className="form-input"
          style={{ maxWidth: "190px" }}
          value={sortOrder}
          onChange={(e) => setSortOrder(e.target.value)}
        >
          <option value="">Sort: Default</option>
          <option value="price_asc">Price: Low to High (₹)</option>
          <option value="price_desc">Price: High to Low (₹)</option>
        </select>

        <button type="submit" className="btn btn-secondary">
          <Search size={16} />
          <span>Search</span>
        </button>
      </form>

      {loading ? (
        <LoadingSpinner title="Loading verified products..." />
      ) : hasActiveFilter ? (
        filteredProducts.length === 0 ? (
          <EmptyStateIllustration
            title="No Matching Products Found"
            description="Try clearing your search or selecting a different category, crop, or disease."
            action={
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => {
                  setSelectedCategory("all");
                  setSelectedCrop("all");
                  setSelectedDisease("all");
                  setSortOrder("");
                  setSearchQuery("");
                }}
              >
                Reset All Filters
              </button>
            }
          />
        ) : (
          <section>
            <h2 className="section-title" style={{ marginTop: 0 }}>
              Search &amp; Filter Results ({filteredProducts.length})
            </h2>
            <div className="products-grid">
              {filteredProducts.map((prod) => (
                <ProductCard
                  key={prod.product_id}
                  product={prod}
                  showAdminActions
                  onEdit={openEditModal}
                  onDelete={handleDelete}
                />
              ))}
            </div>
          </section>
        )
      ) : (
        <>
          {/* Section 1: Featured Agricultural Products */}
          <h2 className="section-title" style={{ marginTop: 0 }}>
            Featured Agricultural Products
          </h2>
          <div className="products-grid">
            {featuredProducts.map((prod) => (
              <ProductCard
                key={`feat-${prod.product_id}`}
                product={prod}
                showAdminActions
                onEdit={openEditModal}
                onDelete={handleDelete}
              />
            ))}
          </div>

          {/* Section 2: Recommended for Your Crop */}
          <h2 className="section-title">Recommended for Your Crop</h2>
          <div className="tab-row">
            {CROPS.map((crop) => (
              <button
                type="button"
                key={crop}
                className={`tab-btn ${recommendedCropTab === crop ? "active" : ""}`}
                onClick={() => setRecommendedCropTab(crop)}
              >
                {crop}
              </button>
            ))}
          </div>
          <div className="products-grid">
            {cropRecommendedProducts.map((prod) => (
              <ProductCard
                key={`crop-${prod.product_id}`}
                product={prod}
                showAdminActions
                onEdit={openEditModal}
                onDelete={handleDelete}
              />
            ))}
          </div>

          {/* Section 3: Organic Products */}
          <h2 className="section-title">Organic &amp; Bio-Control Products</h2>
          <div className="products-grid">
            {organicProducts.map((prod) => (
              <ProductCard
                key={`org-${prod.product_id}`}
                product={prod}
                showAdminActions
                onEdit={openEditModal}
                onDelete={handleDelete}
              />
            ))}
          </div>

          {/* Section 4: Fertilizers & Soil Nutrition */}
          <h2 className="section-title">Fertilizers &amp; Soil Health</h2>
          <div className="products-grid">
            {fertilizerProducts.map((prod) => (
              <ProductCard
                key={`fert-${prod.product_id}`}
                product={prod}
                showAdminActions
                onEdit={openEditModal}
                onDelete={handleDelete}
              />
            ))}
          </div>

          {/* Section 5: Disease Management Products */}
          <h2 className="section-title">Disease Management Products</h2>
          <div className="products-grid">
            {diseaseManagementProducts.map((prod) => (
              <ProductCard
                key={`dm-${prod.product_id}`}
                product={prod}
                showAdminActions
                onEdit={openEditModal}
                onDelete={handleDelete}
              />
            ))}
          </div>

          {/* Section 6: Popular Products */}
          <h2 className="section-title">Popular Products</h2>
          <div className="products-grid">
            {popularProducts.map((prod) => (
              <ProductCard
                key={`pop-${prod.product_id}`}
                product={prod}
                showAdminActions
                onEdit={openEditModal}
                onDelete={handleDelete}
              />
            ))}
          </div>
        </>
      )}

      <div className="alert alert-warning" style={{ marginTop: "26px" }}>
        <ShieldAlert size={22} />
        <span>
          Prices shown in INR (₹) reflect the last verified retail reference and may vary by
          location or seller offers. Always follow Indian agricultural regulations and consult a
          local agricultural officer before applying chemical pesticides or fertilizers.
        </span>
      </div>

      {/* Admin Add / Edit Modal */}
      {modalOpen && (
        <div className="modal-backdrop" role="dialog" aria-modal="true">
          <div className="modal-card card modal-wide">
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                marginBottom: "14px",
              }}
            >
              <h2 style={{ margin: 0, color: "var(--heading-color)" }}>
                {editingId ? "Edit Verified Product" : "Add Verified Product"}
              </h2>
              <button
                type="button"
                className="hamburger-btn"
                style={{ display: "grid" }}
                onClick={() => setModalOpen(false)}
                aria-label="Close modal"
              >
                <X size={20} />
              </button>
            </div>

            <form className="auth-form" onSubmit={handleSaveProduct}>
              <div className="grid-2">
                <div className="form-group">
                  <label className="form-label">Product Name *</label>
                  <input
                    required
                    className="form-input"
                    value={formState.product_name}
                    onChange={(e) =>
                      setFormState({ ...formState, product_name: e.target.value })
                    }
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Brand *</label>
                  <input
                    required
                    className="form-input"
                    value={formState.brand}
                    onChange={(e) => setFormState({ ...formState, brand: e.target.value })}
                  />
                </div>
              </div>

              <div className="grid-3">
                <div className="form-group">
                  <label className="form-label">Category *</label>
                  <select
                    className="form-input"
                    value={formState.category}
                    onChange={(e) =>
                      setFormState({ ...formState, category: e.target.value })
                    }
                  >
                    {CATEGORIES.map((c) => (
                      <option key={c} value={c}>
                        {c}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="form-group">
                  <label className="form-label">Price (INR ₹)</label>
                  <input
                    type="number"
                    min="0"
                    step="1"
                    className="form-input"
                    placeholder="Leave blank if unavailable"
                    value={formState.price}
                    onChange={(e) => setFormState({ ...formState, price: e.target.value })}
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Pack Size *</label>
                  <input
                    required
                    className="form-input"
                    placeholder="e.g. 500 ml, 1 kg"
                    value={formState.pack_size}
                    onChange={(e) =>
                      setFormState({ ...formState, pack_size: e.target.value })
                    }
                  />
                </div>
              </div>

              <div className="grid-2">
                <div className="form-group">
                  <label className="form-label">Original MRP (INR ₹, optional)</label>
                  <input
                    type="number"
                    min="0"
                    step="1"
                    className="form-input"
                    value={formState.original_price}
                    onChange={(e) =>
                      setFormState({ ...formState, original_price: e.target.value })
                    }
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Price Last Verified Date</label>
                  <input
                    type="date"
                    className="form-input"
                    value={formState.last_price_updated}
                    onChange={(e) =>
                      setFormState({ ...formState, last_price_updated: e.target.value })
                    }
                  />
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">Description *</label>
                <textarea
                  required
                  rows={2}
                  className="form-input"
                  value={formState.description}
                  onChange={(e) =>
                    setFormState({ ...formState, description: e.target.value })
                  }
                />
              </div>

              <div className="grid-2">
                <div className="form-group">
                  <label className="form-label">Active Ingredients *</label>
                  <input
                    required
                    className="form-input"
                    value={formState.ingredients}
                    onChange={(e) =>
                      setFormState({ ...formState, ingredients: e.target.value })
                    }
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Manufacturer *</label>
                  <input
                    required
                    className="form-input"
                    value={formState.manufacturer}
                    onChange={(e) =>
                      setFormState({ ...formState, manufacturer: e.target.value })
                    }
                  />
                </div>
              </div>

              <div className="grid-2">
                <div className="form-group">
                  <label className="form-label">Supported Crops (comma-separated) *</label>
                  <input
                    required
                    className="form-input"
                    value={formState.supported_crops}
                    onChange={(e) =>
                      setFormState({ ...formState, supported_crops: e.target.value })
                    }
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Target Diseases (comma-separated) *</label>
                  <input
                    required
                    className="form-input"
                    value={formState.target_diseases}
                    onChange={(e) =>
                      setFormState({ ...formState, target_diseases: e.target.value })
                    }
                  />
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">Label Application Instructions *</label>
                <textarea
                  required
                  rows={2}
                  className="form-input"
                  value={formState.application_instructions}
                  onChange={(e) =>
                    setFormState({
                      ...formState,
                      application_instructions: e.target.value,
                    })
                  }
                />
              </div>

              <div className="form-group">
                <label className="form-label">Safety Information *</label>
                <textarea
                  required
                  rows={2}
                  className="form-input"
                  value={formState.safety_information}
                  onChange={(e) =>
                    setFormState({ ...formState, safety_information: e.target.value })
                  }
                />
              </div>

              <div className="grid-2">
                <div className="form-group">
                  <label className="form-label">Verified Purchase URL</label>
                  <input
                    type="url"
                    className="form-input"
                    value={formState.purchase_url}
                    onChange={(e) =>
                      setFormState({ ...formState, purchase_url: e.target.value })
                    }
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">
                    <Upload size={14} style={{ verticalAlign: "middle" }} /> Upload
                    Product Photo (optional)
                  </label>
                  <input
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    className="form-input"
                    onChange={(e) => setPhotoFile(e.target.files?.[0] || null)}
                  />
                </div>
              </div>

              <div style={{ display: "flex", gap: "18px", flexWrap: "wrap" }}>
                <label className="checkbox-label">
                  <input
                    type="checkbox"
                    checked={formState.is_featured}
                    onChange={(e) =>
                      setFormState({ ...formState, is_featured: e.target.checked })
                    }
                  />
                  <span>Featured Product</span>
                </label>
                <label className="checkbox-label">
                  <input
                    type="checkbox"
                    checked={formState.is_popular}
                    onChange={(e) =>
                      setFormState({ ...formState, is_popular: e.target.checked })
                    }
                  />
                  <span>Popular Product</span>
                </label>
              </div>

              <div style={{ display: "flex", gap: "10px", justifyContent: "flex-end" }}>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setModalOpen(false)}
                >
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary" disabled={saving}>
                  {saving ? "Saving..." : editingId ? "Update Product" : "Save Product"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
