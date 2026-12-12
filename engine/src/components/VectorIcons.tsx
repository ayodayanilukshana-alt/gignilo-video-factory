import React from "react";

export const VectorIcon: React.FC<{ kind: "lk" | "in" | "globe" | "bot" | "whatsapp" | "shield" | "cursor" | "search"; size?: number; color?: string }> = ({
  kind,
  size = 28,
  color = "#111317",
}) => {
  if (kind === "lk") {
    return (
      <svg width={size * 1.35} height={size} viewBox="0 0 28 20" style={{ borderRadius: 4, flexShrink: 0 }}>
        <rect width="28" height="20" fill="#FFBE29" />
        <rect x="2" y="2" width="4" height="16" fill="#00534E" />
        <rect x="6" y="2" width="4" height="16" fill="#EB7400" />
        <rect x="11.5" y="2" width="14.5" height="16" fill="#8D153A" />
        <circle cx="18.7" cy="10" r="3.4" fill="#FFBE29" />
      </svg>
    );
  }
  if (kind === "in") {
    return (
      <svg width={size * 1.35} height={size} viewBox="0 0 28 20" style={{ borderRadius: 4, flexShrink: 0 }}>
        <rect width="28" height="6.7" y="0" fill="#FF9933" />
        <rect width="28" height="6.7" y="6.7" fill="#FFFFFF" />
        <rect width="28" height="6.6" y="13.4" fill="#138808" />
        <circle cx="14" cy="10" r="2.2" fill="none" stroke="#000080" strokeWidth="1.2" />
      </svg>
    );
  }
  if (kind === "globe") {
    return (
      <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2.1" style={{ flexShrink: 0 }}>
        <circle cx="12" cy="12" r="9.5" />
        <ellipse cx="12" cy="12" rx="4.2" ry="9.5" />
        <line x1="2.5" y1="12" x2="21.5" y2="12" />
      </svg>
    );
  }
  if (kind === "bot") {
    return (
      <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2.1" style={{ flexShrink: 0 }}>
        <path d="M21 3L3 10.5l6.5 2.5L17 7l-5.5 7.5L18 21l3-18z" fill={color} fillOpacity="0.16" strokeLinejoin="round" />
      </svg>
    );
  }
  if (kind === "whatsapp") {
    return (
      <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2.1" style={{ flexShrink: 0 }}>
        <path d="M12 2.5a9.2 9.2 0 0 0-7.9 13.9L3 21.5l5.3-1.4A9.2 9.2 0 1 0 12 2.5z" fill={color} fillOpacity="0.18" strokeLinejoin="round" />
        <path d="M9.2 8.8c-.3-.6-.6-.6-.9-.6h-.7c-.3 0-.7.1-1 .5-.4.4-1.3 1.2-1.3 3s1.3 3.4 1.5 3.7c.2.3 2.5 4 6.2 5.4 3 1.2 3.7 1 4.3.9.7-.1 2.1-.9 2.4-1.7.3-.8.3-1.5.2-1.7-.1-.2-.4-.3-.8-.5s-2.1-1-2.4-1.1c-.3-.1-.6-.2-.8.2-.2.3-.9 1.1-1.1 1.3-.2.2-.4.3-.8.1-.4-.2-1.6-.6-3-1.9-1.1-1-1.9-2.2-2.1-2.6-.2-.4 0-.6.2-.8l.6-.7c.2-.2.3-.4.4-.6.1-.2.1-.4 0-.6-.1-.2-.8-1.9-1.1-2.5z" fill={color} stroke="none" />
      </svg>
    );
  }
  if (kind === "shield") {
    return (
      <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2.2" style={{ flexShrink: 0 }}>
        <path d="M12 2l8 4v6c0 5.5-3.4 9.7-8 11-4.6-1.3-8-5.5-8-11V6l8-4z" fill={color} fillOpacity="0.16" />
        <path d="M8.5 12.5l2.5 2.5 5-5" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    );
  }
  if (kind === "search") {
    return (
      <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2.6" strokeLinecap="round">
        <circle cx="11" cy="11" r="7.5" />
        <line x1="16.8" y1="16.8" x2="21.5" y2="21.5" />
      </svg>
    );
  }
  // Animated Mac/After-Effects crisp pointer cursor
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" style={{ filter: "drop-shadow(0 6px 10px rgba(0,0,0,0.28))" }}>
      <path d="M6 3 L26 17 L16.5 18.8 L20.5 28 L16.2 29.8 L12.2 20.6 L6 25.5 Z" fill="#111317" stroke="#FFFFFF" strokeWidth="2.4" strokeLinejoin="round" />
    </svg>
  );
};
