import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import Footer from "./components/Footer";
import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";
import { AuthProvider } from "./context/AuthContext";
import { LanguageProvider } from "./context/LanguageContext";
import { ThemeProvider } from "./context/ThemeContext";
import AdvisoryPage from "./pages/AdvisoryPage";
import DetectPage from "./pages/DetectPage";
import HistoryPage from "./pages/HistoryPage";
import HomePage from "./pages/HomePage";
import LoginPage from "./pages/LoginPage";
import ProductDetailPage from "./pages/ProductDetailPage";
import ProductsPage from "./pages/ProductsPage";
import ResultsPage from "./pages/ResultsPage";

function ProtectedLayout({ children }) {
  return (
    <ProtectedRoute>
      <div className="app-shell">
        <Navbar />
        <main className="main-content">{children}</main>
        <Footer />
      </div>
    </ProtectedRoute>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <LanguageProvider>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/" element={<LoginPage />} />
              <Route
                path="/home"
                element={
                  <ProtectedLayout>
                    <HomePage />
                  </ProtectedLayout>
                }
              />
              <Route
                path="/detect"
                element={
                  <ProtectedLayout>
                    <DetectPage />
                  </ProtectedLayout>
                }
              />
              <Route
                path="/results"
                element={
                  <ProtectedLayout>
                    <ResultsPage />
                  </ProtectedLayout>
                }
              />
              <Route
                path="/advisory"
                element={
                  <ProtectedLayout>
                    <AdvisoryPage />
                  </ProtectedLayout>
                }
              />
              <Route
                path="/history"
                element={
                  <ProtectedLayout>
                    <HistoryPage />
                  </ProtectedLayout>
                }
              />
              <Route
                path="/products"
                element={
                  <ProtectedLayout>
                    <ProductsPage />
                  </ProtectedLayout>
                }
              />
              <Route
                path="/products/:productId"
                element={
                  <ProtectedLayout>
                    <ProductDetailPage />
                  </ProtectedLayout>
                }
              />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </LanguageProvider>
    </ThemeProvider>
  );
}
