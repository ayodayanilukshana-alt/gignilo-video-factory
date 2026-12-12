import React from "react";

export const RegionBadge: React.FC<{ code: "LK" | "IN" | "GLOBAL" }> = ({ code }) => {
  const flag =
    code === "LK" ? (
      <svg width="26" height="18" viewBox="0 0 28 20" style={{ borderRadius: 3 }}>
        <rect width="28" height="20" fill="#FFBE29" />
        <rect x="2" y="2" width="4" height="16" fill="#00534E" />
        <rect x="6" y="2" width="4" height="16" fill="#EB7400" />
        <rect x="11.5" y="2" width="14.5" height="16" fill="#8D153A" />
        <circle cx="18.7" cy="10" r="3.5" fill="#FFBE29" />
      </svg>
    ) : code === "IN" ? (
      <svg width="26" height="18" viewBox="0 0 28 20" style={{ borderRadius: 3 }}>
        <rect width="28" height="6.7" y="0" fill="#FF9933" />
        <rect width="28" height="6.7" y="6.7" fill="#FFFFFF" />
        <rect width="28" height="6.6" y="13.4" fill="#138808" />
        <circle cx="14" cy="10" r="2.2" fill="none" stroke="#000080" strokeWidth="1.2" />
      </svg>
    ) : (
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" strokeWidth="2.2">
        <circle cx="12" cy="12" r="9.5" />
        <ellipse cx="12" cy="12" rx="4.2" ry="9.5" />
        <line x1="2.5" y1="12" x2="21.5" y2="12" />
      </svg>
    );

  const label = code === "LK" ? "SRI LANKA" : code === "IN" ? "INDIA" : "WORLDWIDE";
  return (
    <div style={{ display: "inline-flex", alignItems: "center", gap: 10, padding: "8px 18px", borderRadius: 999, background: "rgba(13,20,32,0.88)", border: "1.5px solid rgba(255,255,255,0.22)" }}>
      {flag}
      <span style={{ fontFamily: "Inter, sans-serif", fontWeight: 800, fontSize: 18, color: "#FFFFFF", letterSpacing: 1 }}>{label}</span>
    </div>
  );
};
