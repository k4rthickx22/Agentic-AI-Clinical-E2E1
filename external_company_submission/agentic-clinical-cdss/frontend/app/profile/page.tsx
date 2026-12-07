"use client";

import { AppShell } from "@/components/AppShell";
import { Card, CardContent } from "@/components/ui/card";
import { useAuth } from "@/hooks/useAuth";
import { useLang } from "@/hooks/useLang";

export default function ProfilePage() {
  const { user } = useAuth();
  const { t } = useLang();

  return (
    <AppShell>
      <h1 className="mb-6 text-2xl font-bold tracking-tight">{t("profile_title")}</h1>

      <Card>
        <CardContent className="pt-5">
          {user ? (
            <div className="space-y-3">
              <div className="flex items-center gap-3">
                <span className="flex h-12 w-12 items-center justify-center rounded-full bg-primary text-lg font-bold text-primary-foreground">
                  {user.name.slice(0, 1).toUpperCase()}
                </span>
                <div>
                  <p className="font-semibold">{user.name}</p>
                  <p className="text-sm text-muted-foreground">
                    {t("profile_signed_in_as")} {user.email}
                  </p>
                </div>
              </div>
              <div className="flex justify-between border-t border-border pt-3 text-sm">
                <span className="text-muted-foreground">{t("profile_role")}</span>
                <span className="capitalize">{user.role}</span>
              </div>
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">{t("profile_not_signed_in")}</p>
          )}
        </CardContent>
      </Card>
    </AppShell>
  );
}
