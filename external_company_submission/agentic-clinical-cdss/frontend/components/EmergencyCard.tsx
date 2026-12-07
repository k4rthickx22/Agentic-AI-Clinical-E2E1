"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useLang } from "@/hooks/useLang";
import type { EmergencyContacts } from "@/lib/types";

export function EmergencyCard({
  contacts,
  prominent = false,
}: {
  contacts: EmergencyContacts;
  prominent?: boolean;
}) {
  const { t } = useLang();
  const [locating, setLocating] = useState(false);
  const [locationError, setLocationError] = useState<string | null>(null);

  function findNearbyHospitals() {
    setLocationError(null);

    if (!("geolocation" in navigator)) {
      window.open(contacts.nearby_hospitals_search_url, "_blank", "noopener,noreferrer");
      return;
    }

    setLocating(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setLocating(false);
        const { latitude, longitude } = pos.coords;
        // Centers the map on the browser's actual GPS coordinates instead of
        // relying on Google's own (often wrong) IP-based location guess.
        // "near me" phrasing + a tighter zoom (17z ~ a few hundred meters)
        // biases Google's ranking toward actual proximity, not just
        // centering the map -- a wide zoom lets highly-rated but distant
        // results outrank the truly nearby ones.
        const url = `https://www.google.com/maps/search/hospitals+near+me/@${latitude},${longitude},17z`;
        window.open(url, "_blank", "noopener,noreferrer");
      },
      () => {
        setLocating(false);
        setLocationError(t("emergency_location_denied"));
        window.open(contacts.nearby_hospitals_search_url, "_blank", "noopener,noreferrer");
      },
      { enableHighAccuracy: true, timeout: 8000 }
    );
  }

  return (
    <Card className={prominent ? "border-destructive bg-destructive/5" : "border-border"}>
      <CardHeader>
        <CardTitle className={prominent ? "text-destructive" : undefined}>
          🚑 {t("emergency_title")}
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-2">
        <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
          <a
            href={`tel:${contacts.ambulance_number}`}
            className="flex items-center justify-between rounded-md border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm font-semibold text-destructive hover:bg-destructive/20"
          >
            {t("emergency_call_ambulance")}
            <span>{contacts.ambulance_number}</span>
          </a>
          <a
            href={`tel:${contacts.national_emergency_number}`}
            className="flex items-center justify-between rounded-md border border-border bg-secondary/40 px-3 py-2 text-sm hover:bg-secondary"
          >
            {t("emergency_national_number")}
            <span>{contacts.national_emergency_number}</span>
          </a>
          <a
            href={`tel:${contacts.poison_control_number}`}
            className="flex items-center justify-between rounded-md border border-border bg-secondary/40 px-3 py-2 text-sm hover:bg-secondary"
          >
            {t("emergency_poison_control")}
            <span>{contacts.poison_control_number}</span>
          </a>
        </div>

        <button
          type="button"
          onClick={findNearbyHospitals}
          disabled={locating}
          className="block w-full rounded-md border border-primary/50 bg-primary/10 px-3 py-2 text-center text-sm font-semibold text-primary hover:bg-primary/20 disabled:opacity-60"
        >
          📍 {locating ? t("emergency_locating") : t("emergency_find_hospitals")}
        </button>
        {locationError && <p className="text-xs text-warning">{locationError}</p>}

        <p className="text-xs text-muted-foreground">{t("emergency_note")}</p>
      </CardContent>
    </Card>
  );
}
