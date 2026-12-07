"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Sparkles, Stethoscope, MessageSquare, FileText, BarChart3, User, Leaf } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/hooks/useAuth";
import { useLang } from "@/hooks/useLang";
import { useBackendStatus } from "@/hooks/useBackendStatus";
import { LANG_LABELS, type Lang } from "@/lib/i18n";
import { cn } from "@/lib/utils";

const navItems = [
  { href: "/clinic", labelKey: "sidebar_diagnose" as const, icon: Stethoscope },
  { href: "/chat", labelKey: "sidebar_chat" as const, icon: MessageSquare },
  { href: "/lifestyle", labelKey: "sidebar_lifestyle" as const, icon: Leaf },
  { href: "/history", labelKey: "sidebar_history" as const, icon: FileText },
  { href: "/dashboard", labelKey: "sidebar_analytics" as const, icon: BarChart3 },
  { href: "/profile", labelKey: "sidebar_profile" as const, icon: User },
];

export function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuth();
  const { lang, setLang, t } = useLang();
  const { online } = useBackendStatus();

  return (
    <aside className="flex h-full w-[260px] flex-shrink-0 flex-col border-r border-border bg-card px-4 py-5">
      <Link href="/landing" className="mb-1 flex items-center gap-3">
        <span className="brand-gradient-bg flex h-10 w-10 items-center justify-center rounded-xl text-lg">
          🩺
        </span>
        <div>
          <div className="flex items-center gap-1.5 font-extrabold leading-none">
            <span>Med</span>
            <span className="brand-gradient-text">AI</span>
            <span className="rounded bg-secondary px-1.5 py-0.5 text-[10px] font-bold text-secondary-foreground">
              {t("brand_badge")}
            </span>
          </div>
        </div>
      </Link>
      <p className="mb-5 text-[11px] leading-snug text-muted-foreground">{t("brand_tagline")}</p>

      <Link href="/clinic">
        <Button className="mb-4 w-full justify-start gap-2 brand-gradient-bg text-white hover:opacity-90">
          <Sparkles size={16} />
          {t("sidebar_new_assessment")}
        </Button>
      </Link>

      <nav className="flex flex-col gap-1">
        {navItems.map((item) => {
          const Icon = item.icon;
          const active = pathname === item.href;
          return (
            <Link key={item.href} href={item.href}>
              <div
                className={cn(
                  "flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                  active
                    ? "bg-secondary text-secondary-foreground"
                    : "text-muted-foreground hover:bg-secondary/60 hover:text-foreground"
                )}
              >
                <Icon size={17} />
                {t(item.labelKey)}
              </div>
            </Link>
          );
        })}
      </nav>

      <div className="mt-6">
        <p className="mb-2 text-[11px] font-semibold uppercase tracking-wide text-muted-foreground">
          {t("sidebar_language")}
        </p>
        <div className="grid grid-cols-3 gap-1.5">
          {(Object.keys(LANG_LABELS) as Lang[]).map((l) => (
            <button
              key={l}
              onClick={() => setLang(l)}
              className={cn(
                "rounded-md border px-1.5 py-1.5 text-xs font-semibold transition-colors",
                lang === l
                  ? "border-primary bg-primary text-primary-foreground"
                  : "border-border bg-transparent text-muted-foreground hover:text-foreground"
              )}
            >
              {LANG_LABELS[l]}
            </button>
          ))}
        </div>
      </div>

      <div className="mt-auto space-y-3 pt-6">
        <div className="rounded-lg border border-destructive/40 bg-destructive/10 p-3">
          <p className="text-[11px] font-bold uppercase tracking-wide text-destructive">
            {t("sidebar_backend_server")}
          </p>
          <div className="mt-1 flex items-center gap-1.5 text-xs">
            <span
              className={cn("h-2 w-2 rounded-full", online ? "bg-success" : "bg-destructive")}
            />
            <span className={online ? "text-success" : "text-destructive"}>
              {online ? t("sidebar_online") : t("sidebar_offline")}
            </span>
          </div>
        </div>

        {user ? (
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-xs font-bold text-primary-foreground">
              {user.name.slice(0, 1).toUpperCase()}
            </span>
            <button
              onClick={() => {
                logout();
                router.push("/");
              }}
              className="flex-1 rounded-lg border border-border py-2 text-sm font-semibold text-muted-foreground hover:text-foreground"
            >
              {t("sign_out")}
            </button>
          </div>
        ) : (
          <Link href="/">
            <Button variant="outline" className="w-full">
              {t("sign_in")}
            </Button>
          </Link>
        )}
      </div>
    </aside>
  );
}
