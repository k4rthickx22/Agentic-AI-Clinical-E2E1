"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { authService } from "@/services/authService";
import { useAuth } from "@/hooks/useAuth";
import { useLang } from "@/hooks/useLang";

export default function LoginPage() {
  const { user, login } = useAuth();
  const { t } = useLang();
  const router = useRouter();

  const [mode, setMode] = useState<"login" | "signup">("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("patient");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // Already signed in -- skip straight to the app instead of showing
    // the login form again.
    if (user) {
      router.replace("/landing");
    }
  }, [user, router]);

  async function submit() {
    setError(null);
    setLoading(true);
    try {
      const res =
        mode === "login"
          ? await authService.login(email, password)
          : await authService.signup(name, email, password, role);
      login(res.access_token, res.user);
      router.push("/landing");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  if (user) return null;

  return (
    <div className="flex min-h-screen items-center justify-center bg-background px-4">
      <div className="w-full max-w-sm">
        <Link href="/landing" className="mb-8 flex items-center justify-center gap-2 text-lg font-extrabold">
          <span className="brand-gradient-bg flex h-9 w-9 items-center justify-center rounded-xl text-lg">
            🩺
          </span>
          <span>Med</span>
          <span className="brand-gradient-text">AI</span>
          <span className="rounded bg-secondary px-1.5 py-0.5 text-[10px] font-bold text-secondary-foreground">
            {t("brand_badge")}
          </span>
        </Link>

        <Card>
          <CardHeader>
            <CardTitle className="text-center">
              {mode === "login" ? t("auth_signin_title") : t("auth_signup_title")}
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {mode === "signup" && (
              <div>
                <Label htmlFor="name">{t("auth_name")}</Label>
                <Input id="name" value={name} onChange={(e) => setName(e.target.value)} />
              </div>
            )}
            <div>
              <Label htmlFor="email">{t("auth_email")}</Label>
              <Input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
            </div>
            <div>
              <Label htmlFor="password">{t("auth_password")}</Label>
              <Input
                id="password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && submit()}
              />
            </div>

            {mode === "signup" && (
              <div>
                <Label htmlFor="role">Account type</Label>
                <select
                  id="role"
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                  className="h-9 w-full rounded-md border border-input bg-card px-3 text-sm shadow-sm"
                >
                  <option value="patient">Patient</option>
                  <option value="doctor">Doctor</option>
                  <option value="nurse">Nurse</option>
                  <option value="resident">Resident</option>
                </select>
              </div>
            )}

            <Button className="w-full" onClick={submit} disabled={loading}>
              {loading ? t("auth_please_wait") : mode === "login" ? t("auth_signin_title") : t("auth_signup_title")}
            </Button>

            {error && <p className="text-sm text-destructive">{error}</p>}

            <p className="text-center text-sm text-muted-foreground">
              {mode === "login" ? t("auth_no_account") : t("auth_have_account")}
              <button
                className="font-semibold text-primary underline underline-offset-2"
                onClick={() => setMode(mode === "login" ? "signup" : "login")}
              >
                {mode === "login" ? t("auth_create_one") : t("auth_signin_instead")}
              </button>
            </p>
          </CardContent>
        </Card>

        <p className="mt-6 text-center text-xs text-muted-foreground">
          <Link href="/landing" className="hover:text-foreground">
            Learn more about MedAI →
          </Link>
        </p>
      </div>
    </div>
  );
}
