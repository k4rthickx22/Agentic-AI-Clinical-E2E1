"use client";

import React, { useEffect, useState } from "react";
import { useOnlineStatus } from "@/hooks/useOnlineStatus";

export function OfflineBanner() {
  const isOnline = useOnlineStatus();
  const [showRestored, setShowRestored] = useState(false);
  const [hasBeenOffline, setHasBeenOffline] = useState(false);

  useEffect(() => {
    if (!isOnline) {
      setHasBeenOffline(true);
    } else if (hasBeenOffline) {
      setShowRestored(true);
      const timer = setTimeout(() => {
        setShowRestored(false);
        setHasBeenOffline(false);
      }, 3500);
      return () => clearTimeout(timer);
    }
  }, [isOnline, hasBeenOffline]);

  if (!isOnline) {
    return (
      <div
        role="status"
        aria-live="assertive"
        style={{
          position: "sticky",
          top: 0,
          zIndex: 10000,
          background: "#dc2626",
          color: "#ffffff",
          padding: "8px 16px",
          textAlign: "center",
          fontSize: 13,
          fontWeight: 600,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 8,
          boxShadow: "0 2px 8px rgba(0,0,0,0.3)",
        }}
      >
        <span>📡</span>
        <span>Internet connection unavailable. Clinical AI processing requires an active network.</span>
      </div>
    );
  }

  if (showRestored) {
    return (
      <div
        role="status"
        aria-live="polite"
        style={{
          position: "sticky",
          top: 0,
          zIndex: 10000,
          background: "#059669",
          color: "#ffffff",
          padding: "8px 16px",
          textAlign: "center",
          fontSize: 13,
          fontWeight: 600,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 8,
          boxShadow: "0 2px 8px rgba(0,0,0,0.3)",
          animation: "fadeUp 0.3s ease",
        }}
      >
        <span>✅</span>
        <span>Internet connection restored.</span>
      </div>
    );
  }

  return null;
}
