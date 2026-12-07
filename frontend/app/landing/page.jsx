"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { loginUser, registerUser, forgotPassword } from "@/services/api";
import VitalsPanel from "@/components/VitalsPanel";

const ACCENT = "#3b7eff";
const SUCCESS = "#30d158";
const WARNING = "#ffd60a";
const DANGER = "#ff453a";
const PURPLE = "#a78bfa";
const CYAN = "#00d2ff";
const TEXT = "#f2f2f7";
const TEXT2 = "rgba(242,242,247,0.68)";
const TEXT3 = "rgba(242,242,247,0.38)";
const BORDER = "rgba(255,255,255,0.09)";
const SURFACE = "rgba(255,255,255,0.035)";

const css = `
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-text-size-adjust: 100%; scroll-behavior: smooth; }
body {
  background: #030712;
  color: ${TEXT};
  font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, sans-serif;
  -webkit-font-smoothing: antialiased;
  overflow-x: hidden;
}

/* Ambient glow blobs */
.bg-blobs { position: fixed; inset: 0; overflow: hidden; z-index: 0; pointer-events: none; }
.blob { position: absolute; border-radius: 50%; filter: blur(100px); animation: float 20s ease-in-out infinite; opacity: 0.8; }
.blob1 { width: 750px; height: 750px; background: radial-gradient(circle, rgba(59,126,255,0.22) 0%, transparent 70%); top: -260px; left: -220px; animation-delay: 0s; }
.blob2 { width: 700px; height: 700px; background: radial-gradient(circle, rgba(167,139,250,0.18) 0%, transparent 70%); bottom: -150px; right: -200px; animation-delay: -7s; }
.blob3 { width: 500px; height: 500px; background: radial-gradient(circle, rgba(0,210,255,0.12) 0%, transparent 70%); top: 45%; left: 60%; animation-delay: -14s; }
.blob4 { width: 450px; height: 450px; background: radial-gradient(circle, rgba(48,209,88,0.1) 0%, transparent 70%); top: 30%; left: 5%; animation-delay: -3s; }

@keyframes float {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(35px, -30px) scale(1.08); }
  66% { transform: translate(-25px, 35px) scale(0.92); }
}

.grid-overlay {
  position: fixed; inset: 0; z-index: 0; pointer-events: none;
  background-image: linear-gradient(rgba(59,126,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(59,126,255,0.03) 1px, transparent 1px);
  background-size: 64px 64px;
}

.page { position: relative; z-index: 1; min-height: 100vh; }

/* Navbar */
.navbar {
  display: flex; align-items: center; justify-content: space-between;
  padding: 16px 54px;
  border-bottom: 1px solid ${BORDER};
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  background: rgba(3,7,18,0.78);
  position: sticky; top: 0; z-index: 100;
  transition: all 0.2s;
}

.logo { display: flex; align-items: center; gap: 11px; font-size: 21px; font-weight: 800; letter-spacing: -0.6px; cursor: pointer; }
.logo-icon {
  width: 40px; height: 40px;
  background: linear-gradient(135deg, #3b7eff 0%, #7c3aed 100%);
  border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 0 20px rgba(59,126,255,0.4);
  border: 1px solid rgba(255,255,255,0.2);
}

.nav-links { display: flex; align-items: center; gap: 34px; }
.nav-link { color: ${TEXT2}; font-size: 14.5px; font-weight: 500; text-decoration: none; transition: all 0.2s; cursor: pointer; display: flex; align-items: center; gap: 6px; }
.nav-link:hover { color: ${TEXT}; transform: translateY(-1px); }

.nav-btns { display: flex; align-items: center; gap: 12px; }

/* Buttons */
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 9px;
  border: none; border-radius: 12px; font-size: 14px; font-weight: 600;
  cursor: pointer; transition: all 0.22s cubic-bezier(0.4, 0, 0.2, 1);
  font-family: inherit; -webkit-tap-highlight-color: transparent;
}
.btn-primary {
  background: linear-gradient(135deg, #3b7eff 0%, #2563eb 100%);
  color: white; padding: 11px 24px;
  border: 1px solid rgba(255,255,255,0.18);
  box-shadow: 0 4px 18px rgba(59,126,255,0.35);
}
.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(59,126,255,0.55);
  filter: brightness(1.05);
}
.btn-secondary {
  background: rgba(255,255,255,0.05);
  border: 1px solid ${BORDER};
  color: ${TEXT}; padding: 11px 22px;
}
.btn-secondary:hover {
  background: rgba(255,255,255,0.09);
  border-color: rgba(255,255,255,0.2);
  transform: translateY(-1px);
}
.btn-glow {
  background: linear-gradient(135deg, #3b7eff 0%, #8b5cf6 50%, #06b6d4 100%);
  color: white; padding: 15px 36px; font-size: 15.5px; border-radius: 14px;
  font-weight: 700; border: 1px solid rgba(255,255,255,0.25);
  box-shadow: 0 0 35px rgba(59,126,255,0.45);
}
.btn-glow:hover {
  transform: translateY(-2px) scale(1.02);
  box-shadow: 0 0 50px rgba(139,92,246,0.65);
}
.btn-nature {
  background: linear-gradient(135deg, #16a34a 0%, #059669 100%);
  color: white; padding: 15px 36px; font-size: 15.5px; border-radius: 14px;
  font-weight: 700; border: 1px solid rgba(34,197,94,0.4);
  box-shadow: 0 0 30px rgba(22,163,74,0.45);
  display: inline-flex; align-items: center; gap: 9px;
}
.btn-nature:hover {
  transform: translateY(-2px) scale(1.02);
  box-shadow: 0 0 50px rgba(34,197,94,0.65);
  filter: brightness(1.06);
}
.btn-lg { padding: 15px 34px; font-size: 15.5px; border-radius: 14px; }
.btn-full { width: 100%; }
.btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none !important; box-shadow: none !important; }

/* Hero Section */
.hero {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  text-align: center; padding: 100px 24px 75px; max-width: 1200px; margin: 0 auto;
}
.hero-badge {
  display: inline-flex; align-items: center; gap: 9px;
  background: linear-gradient(135deg, rgba(59,126,255,0.12) 0%, rgba(167,139,250,0.12) 100%);
  border: 1px solid rgba(59,126,255,0.35);
  border-radius: 100px; padding: 8px 22px;
  font-size: 13px; font-weight: 600; color: #93c5fd;
  margin-bottom: 28px; animation: fadeUp 0.5s ease;
  box-shadow: 0 0 20px rgba(59,126,255,0.15);
}
.badge-pulse {
  width: 8px; height: 8px; border-radius: 50%; background: ${SUCCESS};
  box-shadow: 0 0 10px ${SUCCESS}; animation: pulse 2s ease-in-out infinite;
}
.hero-title {
  font-size: clamp(36px, 7.5vw, 84px);
  font-weight: 800; letter-spacing: -2.8px; line-height: 1.05;
  margin-bottom: 24px; animation: fadeUp 0.5s ease 0.1s both;
}
.hero-gradient {
  background: linear-gradient(135deg, #60a5fa 0%, #c084fc 45%, #34d399 100%);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.hero-subtitle {
  font-size: 19px; color: ${TEXT2}; max-width: 680px; line-height: 1.7;
  margin-bottom: 44px; animation: fadeUp 0.5s ease 0.2s both;
}
.hero-cta {
  display: flex; gap: 16px; flex-wrap: wrap; justify-content: center;
  animation: fadeUp 0.5s ease 0.3s both; margin-bottom: 60px;
}

/* Stats Pill Bar */
.hero-stats-bar {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px;
  background: rgba(255,255,255,0.08);
  border: 1px solid rgba(255,255,255,0.12);
  border-radius: 20px; overflow: hidden;
  max-width: 980px; width: 100%;
  backdrop-filter: blur(20px);
  animation: fadeUp 0.5s ease 0.4s both;
}
.stat-box {
  background: rgba(8,13,28,0.7);
  padding: 24px 20px; text-align: center;
  transition: background 0.2s;
}
.stat-box:hover { background: rgba(59,126,255,0.08); }
.stat-num {
  font-size: 32px; font-weight: 800; letter-spacing: -1px;
  background: linear-gradient(135deg, #ffffff 0%, #93c5fd 100%);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.stat-label { font-size: 12.5px; color: ${TEXT2}; margin-top: 5px; font-weight: 500; }

/* Interactive Simulator Widget */
.sim-section { padding: 40px 24px 80px; max-width: 1160px; margin: 0 auto; }
.sim-card {
  background: linear-gradient(145deg, rgba(15,23,42,0.85) 0%, rgba(8,13,28,0.95) 100%);
  border: 1px solid rgba(59,126,255,0.25);
  border-radius: 28px; padding: 42px;
  box-shadow: 0 20px 80px rgba(0,0,0,0.5), 0 0 40px rgba(59,126,255,0.12);
  position: relative; overflow: hidden;
}
.sim-card::after {
  content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
  background: linear-gradient(90deg, transparent, ${ACCENT}, ${PURPLE}, transparent);
}

/* Sections */
.section { padding: 90px 52px; max-width: 1200px; margin: 0 auto; }
.section-heading { text-align: center; margin-bottom: 56px; }
.section-tag {
  display: inline-flex; align-items: center; gap: 7px;
  font-size: 12px; font-weight: 700; letter-spacing: 0.12em;
  color: ${ACCENT}; text-transform: uppercase; margin-bottom: 12px;
  background: rgba(59,126,255,0.1); border: 1px solid rgba(59,126,255,0.25);
  padding: 5px 14px; border-radius: 100px;
}
.section-title { font-size: 42px; font-weight: 800; letter-spacing: -1.4px; }
.section-sub { font-size: 17.5px; color: ${TEXT2}; margin-top: 14px; max-width: 680px; margin-left: auto; margin-right: auto; line-height: 1.6; }

/* Grid Cards */
.features-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; }
.feature-card {
  background: ${SURFACE}; border: 1px solid ${BORDER};
  border-radius: 24px; padding: 32px 28px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative; overflow: hidden;
  display: flex; flex-direction: column;
}
.feature-card:hover {
  border-color: rgba(59,126,255,0.4);
  transform: translateY(-6px);
  box-shadow: 0 20px 50px rgba(0,0,0,0.4), 0 0 30px rgba(59,126,255,0.15);
}
.feature-icon {
  width: 54px; height: 54px; border-radius: 16px;
  display: flex; align-items: center; justify-content: center;
  font-size: 24px; margin-bottom: 20px; border: 1px solid rgba(255,255,255,0.12);
}
.feature-title { font-size: 18px; font-weight: 700; margin-bottom: 10px; color: ${TEXT}; }
.feature-desc { font-size: 14px; color: ${TEXT2}; line-height: 1.65; flex: 1; }
.feature-badge {
  display: inline-block; font-size: 11px; font-weight: 700;
  padding: 3px 9px; border-radius: 8px; margin-top: 16px;
  background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.1);
  color: ${TEXT2}; align-self: flex-start;
}

/* Agent Architecture Pipeline Grid */
.agent-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px; margin-top: 36px; }
.agent-node {
  background: rgba(15,23,42,0.6);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 18px; padding: 20px 16px;
  text-align: center; transition: all 0.22s;
}
.agent-node:hover {
  border-color: ${ACCENT};
  background: rgba(59,126,255,0.08);
  transform: translateY(-3px);
}
.agent-num {
  font-size: 10px; font-weight: 800; letter-spacing: 0.08em;
  color: ${ACCENT}; margin-bottom: 6px; text-transform: uppercase;
}
.agent-title { font-size: 13.5px; font-weight: 700; color: ${TEXT}; margin-bottom: 4px; }
.agent-role { font-size: 11.5px; color: ${TEXT3}; line-height: 1.4; }

/* Steps */
.steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 22px; margin-top: 52px; }
.step-card {
  background: ${SURFACE}; border: 1px solid ${BORDER};
  border-radius: 22px; padding: 32px 22px; text-align: center;
  transition: all 0.25s; position: relative;
}
.step-card:hover { border-color: rgba(59,126,255,0.35); transform: translateY(-4px); }
.step-num {
  width: 46px; height: 46px; border-radius: 50%;
  background: linear-gradient(135deg, ${ACCENT}, #7c3aed);
  display: flex; align-items: center; justify-content: center;
  font-size: 18px; font-weight: 800; color: white; margin: 0 auto 18px;
  border: 1px solid rgba(255,255,255,0.3);
  box-shadow: 0 0 20px rgba(59,126,255,0.4);
}
.step-title { font-size: 16px; font-weight: 700; margin-bottom: 8px; }
.step-desc { font-size: 13.5px; color: ${TEXT2}; line-height: 1.6; }

/* Testimonials */
.testi-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; margin-top: 48px; }
.testi-card {
  background: ${SURFACE}; border: 1px solid ${BORDER};
  border-radius: 22px; padding: 28px; transition: all 0.25s;
}
.testi-card:hover { border-color: rgba(255,255,255,0.2); transform: translateY(-3px); }
.testi-stars { color: #ffd60a; font-size: 15px; margin-bottom: 12px; letter-spacing: 2px; }
.testi-text { font-size: 14px; color: ${TEXT2}; line-height: 1.7; margin-bottom: 18px; font-style: italic; }
.testi-author { font-size: 13.5px; font-weight: 700; color: ${TEXT}; }
.testi-role { font-size: 12px; color: ${TEXT3}; margin-top: 2px; }

/* CTA Section */
.cta-section { padding: 80px 24px; text-align: center; }
.cta-box {
  max-width: 820px; margin: 0 auto;
  background: radial-gradient(circle at 50% 0%, rgba(59,126,255,0.2) 0%, rgba(124,58,237,0.1) 60%, rgba(8,13,28,0.9) 100%);
  border: 1px solid rgba(59,126,255,0.3);
  border-radius: 32px; padding: 64px 44px;
  box-shadow: 0 20px 80px rgba(0,0,0,0.6), 0 0 50px rgba(59,126,255,0.15);
}
.cta-title { font-size: 40px; font-weight: 800; letter-spacing: -1.2px; margin-bottom: 16px; }
.cta-sub { font-size: 17.5px; color: ${TEXT2}; margin-bottom: 36px; line-height: 1.65; max-width: 600px; margin-left: auto; margin-right: auto; }

/* Footer */
.footer {
  padding: 48px 54px; border-top: 1px solid ${BORDER};
  display: flex; align-items: center; justify-content: space-between;
  flex-wrap: wrap; gap: 20px; color: ${TEXT2}; font-size: 13.5px;
  background: rgba(2,6,15,0.8);
}
.footer-links { display: flex; gap: 24px; }
.footer-link { color: ${TEXT3}; text-decoration: none; cursor: pointer; transition: color 0.2s; }
.footer-link:hover { color: ${TEXT}; }

/* Modal */
.modal-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,0.82);
  backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
  z-index: 500; display: flex; align-items: center; justify-content: center;
  animation: fadeIn 0.2s ease; padding: 16px;
}
.modal {
  background: rgba(10,16,30,0.98); border: 1px solid rgba(59,126,255,0.3);
  border-radius: 26px; padding: 42px; width: 450px; max-width: 100%;
  max-height: 90vh; overflow-y: auto; animation: scaleIn 0.25s ease;
  box-shadow: 0 24px 80px rgba(0,0,0,0.7), 0 0 40px rgba(59,126,255,0.2);
  position: relative;
}
.modal-title { font-size: 26px; font-weight: 800; letter-spacing: -0.7px; margin-bottom: 6px; }
.modal-sub { font-size: 14px; color: ${TEXT2}; margin-bottom: 26px; }
.input-group { margin-bottom: 16px; }
.input-label { font-size: 11.5px; color: ${TEXT2}; font-weight: 600; display: block; margin-bottom: 7px; letter-spacing: 0.05em; text-transform: uppercase; }
.input {
  width: 100%; background: rgba(255,255,255,0.05); border: 1px solid ${BORDER};
  border-radius: 12px; padding: 13px 16px; color: ${TEXT}; font-size: 14px;
  font-family: inherit; outline: none; transition: all 0.2s;
}
.input:focus { border-color: ${ACCENT}; box-shadow: 0 0 0 3px rgba(59,126,255,0.16); background: rgba(255,255,255,0.07); }
.pw-input-wrap { position: relative; display: flex; align-items: center; width: 100%; }
.pw-input-wrap .input { padding-right: 44px; }
.pw-toggle-btn {
  position: absolute; right: 12px; background: transparent; border: none;
  color: rgba(242,242,247,0.5); cursor: pointer; display: flex;
  align-items: center; justify-content: center; padding: 4px; transition: color 0.2s;
}
.pw-toggle-btn:hover { color: #f2f2f7; }
.modal-footer { text-align: center; margin-top: 20px; font-size: 13px; color: ${TEXT2}; }
.modal-footer span { color: ${ACCENT}; cursor: pointer; font-weight: 600; }
.modal-footer span:hover { text-decoration: underline; }
.modal-close {
  position: absolute; top: 18px; right: 18px;
  background: rgba(255,255,255,0.07); border: none; border-radius: 50%;
  width: 34px; height: 34px; color: ${TEXT2}; cursor: pointer; font-size: 15px;
  display: flex; align-items: center; justify-content: center; transition: all 0.2s;
}
.modal-close:hover { background: rgba(255,255,255,0.15); color: ${TEXT}; }

.alert { padding: 12px 16px; border-radius: 10px; font-size: 13px; font-weight: 500; margin-bottom: 16px; }
.alert-error { background: rgba(255,69,58,0.12); border: 1px solid rgba(255,69,58,0.3); color: #ff6b6b; }
.alert-success { background: rgba(48,209,88,0.12); border: 1px solid rgba(48,209,88,0.3); color: #4ade80; }

/* Mobile Menu */
.hamburger { display: none; flex-direction: column; gap: 5px; background: none; border: none; cursor: pointer; padding: 6px; z-index: 200; }
.hamburger span { display: block; width: 22px; height: 2px; background: ${TEXT}; border-radius: 2px; transition: all 0.3s; }
.mobile-nav-overlay {
  display: none; position: fixed; inset: 0; background: rgba(3,7,18,0.98);
  z-index: 150; flex-direction: column; align-items: center; justify-content: center;
  gap: 28px; animation: fadeIn 0.25s ease; padding: 40px 24px;
}
.mobile-nav-overlay.open { display: flex; }
.mobile-nav-link { color: ${TEXT2}; font-size: 20px; font-weight: 600; text-decoration: none; cursor: pointer; }
.mobile-nav-link:hover { color: ${TEXT}; }

.pw-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }

@keyframes pulse { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.4; transform: scale(1.3); } }
@keyframes fadeUp { from { opacity: 0; transform: translateY(24px); } to { opacity: 1; transform: translateY(0); } }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
@keyframes scaleIn { from { opacity: 0; transform: scale(0.93); } to { opacity: 1; transform: scale(1); } }

/* Responsive Breakpoints */
@media (max-width: 1024px) {
  .features-grid { grid-template-columns: repeat(2, 1fr); }
  .agent-grid { grid-template-columns: repeat(3, 1fr); }
  .steps { grid-template-columns: repeat(2, 1fr); }
  .hero-stats-bar { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 768px) {
  .navbar { padding: 14px 20px; }
  .nav-links, .nav-btns { display: none; }
  .hamburger { display: flex; }
  .section { padding: 60px 20px; }
  .hero { padding: 75px 18px 50px; }
  .features-grid, .steps, .testi-grid, .agent-grid { grid-template-columns: 1fr; gap: 16px; }
  .hero-stats-bar { grid-template-columns: 1fr 1fr; }
  .cta-box { padding: 40px 20px; }
  .cta-title { font-size: 28px; }
  .section-title { font-size: 30px; }
  .sim-card { padding: 24px 18px; }
  .pw-grid { grid-template-columns: 1fr; }
  .footer { flex-direction: column; text-align: center; }
}
`;

const FEATURES = [
  {
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#3b7eff" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/>
        <path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/>
        <circle cx="20" cy="10" r="2"/>
      </svg>
    ),
    title: "10-Agent Collaborative AI Pipeline",
    desc: "Multi-stage autonomous reasoning pipeline featuring Intake, Symptom Extractor, Triage Tree, Severity, Supervisor, Drug Selection, Risk, Contraindication, Lab Engine, and Safety agents.",
    badge: "10 Collaborative Agents",
    grad: "linear-gradient(135deg,rgba(59,126,255,0.15),rgba(94,92,230,0.05))"
  },
  {
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#00d2ff" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
        <path d="M12 7v2"/><path d="M12 13h.01"/>
      </svg>
    ),
    title: "Dynamic Clinical Inquiry (Dr. MedAI)",
    desc: "Intelligently presents 3–5 adaptive follow-up questions tailored to your chief complaint, discriminating between mimic conditions and screening for red-flag emergencies.",
    badge: "Adaptive Questioning",
    grad: "linear-gradient(135deg,rgba(0,210,255,0.15),rgba(59,126,255,0.05))"
  },
  {
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#30d158" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
        <path d="m10.5 20.5 10-10a4.95 4.95 0 1 0-7-7l-10 10a4.95 4.95 0 1 0 7 7Z"/>
        <path d="m8.5 8.5 7 7"/>
      </svg>
    ),
    title: "Evidence-Based Precision Treatments",
    desc: "Curated drug recommendations with exact age-adjusted dosages and standardized 2–3 day acute durations (or immediate emergency consultation for critical conditions).",
    badge: "2–3 Day Precision Dosing",
    grad: "linear-gradient(135deg,rgba(48,209,88,0.14),rgba(0,200,150,0.04))"
  },
  {
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#30d158" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
        <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
      </svg>
    ),
    title: "Smart Vitals Checker & NEWS2 Engine",
    desc: "Real-time physiological monitoring with Royal College of Physicians NEWS2 scoring across blood pressure, heart rate, SpO2, and temperature with escalation alerts.",
    badge: "Live NEWS2 Scoring",
    grad: "linear-gradient(135deg,rgba(48,209,88,0.14),rgba(0,200,150,0.04))"
  },
  {
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#4ade80" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2z"/>
        <path d="M8 14s1.5 2 4 2 4-2 4-2"/>
        <line x1="9" y1="9" x2="9.01" y2="9"/><line x1="15" y1="9" x2="15.01" y2="9"/>
      </svg>
    ),
    title: "Lifestyle & Wellness Recommendations",
    desc: "Personalized diet, sleep, hydration, stress management, and exercise plans powered by evidence-based nutrition science to complement clinical treatment.",
    badge: "Holistic Wellness",
    grad: "linear-gradient(135deg,rgba(74,222,128,0.14),rgba(16,185,129,0.04))"
  },
  {
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#c084fc" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/>
        <path d="M19 10v2a7 7 0 0 1-14 0v-2"/>
        <line x1="12" y1="19" x2="12" y2="23"/>
      </svg>
    ),
    title: "Multilingual Speech & Audio Guidance",
    desc: "Full voice-enabled consultation in English, Tamil (தமிழ்), and Hindi (हिन्दी) with automatic speech-to-text input and natural text-to-speech audio feedback.",
    badge: "3 Languages Supported",
    grad: "linear-gradient(135deg,rgba(192,132,252,0.15),rgba(124,58,237,0.05))"
  }
];

const AGENT_PIPELINE = [
  { num: "01", name: "Intake Agent", role: "Adaptive Clinical Inquiry", icon: "👨‍⚕️" },
  { num: "02", name: "Symptom Vectorizer", role: "TF-IDF & NLP Extraction", icon: "🧬" },
  { num: "03", name: "Triage Tree", role: "Plausibility Screening", icon: "🌲" },
  { num: "04", name: "Severity Agent", role: "Red Flag Triage Score", icon: "🚨" },
  { num: "05", name: "Supervisor Agent", role: "Primary Ranker", icon: "⚖️" },
  { num: "06", name: "Drug Selection", role: "Guideline Formulary", icon: "💊" },
  { num: "07", name: "Risk Agent", role: "Patient Age Adjustment", icon: "📊" },
  { num: "08", name: "Contraindication", role: "Allergy & Safety Check", icon: "🛡️" },
  { num: "09", name: "Lab Engine", role: "Selective Blood Tests", icon: "🧪" },
  { num: "10", name: "Report Synthesizer", role: "PDF & History Export", icon: "📄" }
];

const STEPS = [
  {
    num: "1",
    title: "Input Symptoms",
    desc: "Describe your chief complaint via natural voice or text in English, Tamil, or Hindi.",
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/>
      </svg>
    )
  },
  {
    num: "2",
    title: "Dr. MedAI Inquiry",
    desc: "Answer 3–5 adaptive clarifying questions to pinpoint pain character, onset, and duration.",
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/>
      </svg>
    )
  },
  {
    num: "3",
    title: "10-Agent Analysis",
    desc: "The autonomous agentic team screens mimic diseases, checks allergies, and verifies guidelines.",
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
        <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
      </svg>
    )
  },
  {
    num: "4",
    title: "Complete Care Plan",
    desc: "Receive exact medication dosages, lifestyle steps, selective lab tests, and a downloadable PDF.",
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>
      </svg>
    )
  }
];

const TEST_PRESETS = [
  { label: "⚡ Chest & Body Pain", text: "Severe chest pain and body pain", result: "Costochondritis (92%)", duration: "2–3 days", labs: "None (ECG if radiating)" },
  { label: "🤧 Cold & Runny Nose", text: "Mild cough and runny nose for 2 days", result: "Common Cold (96%)", duration: "2–3 days", labs: "No lab tests required" },
  { label: "💥 Acute Migraine", text: "Throbbing one-sided headache with nausea and light sensitivity", result: "Migraine (88%)", duration: "2–3 days", labs: "None required" },
  { label: "🌡️ High Fever & Chills", text: "Periodic high fever with shivering chills and heavy sweating", result: "Malaria / Bacterial Fever", duration: "2–3 days (re-evaluate)", labs: "CBC & Blood Smear" }
];

const TESTIMONIALS = [
  {
    stars: "★★★★★",
    text: "When I had chest wall pain, other symptom checkers incorrectly told me it was a respiratory infection. MedAI's Dr. MedAI inquiry asked if pressing my ribs hurt and correctly diagnosed Costochondritis with safe pain relief advice!",
    author: "Karthik V.",
    role: "Verified Patient · Chennai"
  },
  {
    stars: "★★★★★",
    text: "நான் தமிழில் எனது அறிகுறிகளை கூறினேன். Dr. MedAI உடனே புரிந்து கொண்டு சரியான மருந்துகள் மற்றும் கால அளவை பரிந்துரைத்தது. மிகவும் பயனுள்ளதாக உள்ளது!",
    author: "Priya S.",
    role: "Verified Patient · Coimbatore"
  },
  {
    stars: "★★★★★",
    text: "The selective lab test recommendation is brilliant. It told me I needed a Dengue Platelet count when I had high fever with red spots, saving me valuable time at the hospital.",
    author: "Dr. Arvind R.",
    role: "Clinical Reviewer · Bangalore"
  }
];

const BODY_REGION_DIAGNOSES = {
  head: {
    disease: "Acute Tension-Type Headache / Episodic Migraine without Aura",
    icd10: "ICD-10: G44.209 (Tension-type headache, unspecified)",
    confidence: "94%",
    triage: "LOW",
    triageColor: "#30d158",
    redFlags: "Negative for focal neurological deficits, thunderclap onset, meningismus, or visual field loss.",
    differentials: [
      { name: "Episodic Tension-Type Headache", prob: "94%", type: "Primary Suspect" },
      { name: "Acute Migraine without Aura", prob: "28%", type: "Differential" },
      { name: "Cervicogenic Headache / Neck Strain", prob: "16%", type: "Differential" }
    ],
    drug: "Tab. Paracetamol 500mg + Tab. Ibuprofen 400mg",
    dosage: "1 tablet PO q8h PRN after food (Max 3 doses/24h)",
    adjuvant: "Hydration Therapy (500ml oral fluids) + Dark Room Rest",
    duration: "2–3 Days (Acute Symptomatic Phase)",
    labs: "None indicated for typical acute presentation. Neuroimaging (MRI/CT) strictly reserved if 'SNOOP' red flags emerge.",
    guideline: "American Headache Society (AHS) 2024 Guidelines & NICE Clinical Guideline [CG150]",
    advice: "Maintain strict hydration, rest in a dark quiet room, apply cool compresses to forehead, and avoid caffeine / screen glare.",
    emergencySigns: "Sudden worst headache of life ('thunderclap'), fever with neck stiffness, speech difficulty, or weakness."
  },
  throat_ent: {
    disease: "Acute Viral Pharyngitis / Upper Respiratory Tract Infection",
    icd10: "ICD-10: J02.9 (Acute pharyngitis, unspecified)",
    confidence: "92%",
    triage: "LOW",
    triageColor: "#30d158",
    redFlags: "Centor Score = 1 (Absence of tonsillar exudate, no tender anterior cervical adenopathy, no peritonsillar abscess).",
    differentials: [
      { name: "Viral Pharyngitis (Rhinovirus/Adenovirus)", prob: "92%", type: "Primary Suspect" },
      { name: "Group A Streptococcal (GAS) Pharyngitis", prob: "22%", type: "Differential" },
      { name: "Allergic Rhinitis with Postnasal Drip", prob: "14%", type: "Differential" }
    ],
    drug: "Warm Saline Gargles (0.9% NaCl) + Tab. Paracetamol 500mg",
    dosage: "Gargle 1/2 tsp salt in warm water q4h; Paracetamol 500mg PO q8h PRN for odynophagia",
    adjuvant: "Lozenges (Amylmetacresol / Dichlorobenzyl Alcohol) for topical throat comfort",
    duration: "3 Days (Self-limiting acute phase)",
    labs: "Rapid Antigen Detection Test (RADT) Throat Swab only if modified Centor score >= 3 or bacterial exudates visible.",
    guideline: "Infectious Diseases Society of America (IDSA) Clinical Practice Guideline for Streptococcal Pharyngitis",
    advice: "Drink warm honey-lemon water, use a room humidifier, avoid irritants and cold liquids, rest vocal cords.",
    emergencySigns: "Inability to swallow saliva (drooling), stridor, trismus (difficulty opening jaw), or severe unilateral swelling."
  },
  chest: {
    disease: "Costochondritis / Musculoskeletal Anterior Thoracic Wall Strain",
    icd10: "ICD-10: M94.0 (Chondrocostal junction syndrome)",
    confidence: "96%",
    triage: "LOW",
    triageColor: "#30d158",
    redFlags: "Negative for radiation to left arm/mandible, diaphoresis, dyspnea, syncope, or prior ischemic heart disease history.",
    differentials: [
      { name: "Costochondritis (Musculoskeletal Anterior Wall)", prob: "96%", type: "Primary Suspect" },
      { name: "Gastroesophageal Reflux Disease (GERD)", prob: "18%", type: "Differential" },
      { name: "Intercostal Muscle Strain / Myalgia", prob: "12%", type: "Differential" }
    ],
    drug: "Tab. Ibuprofen 400mg + Gel Diclofenac Diethylamine 1.16%",
    dosage: "Ibuprofen 400mg PO TID with meals; apply Diclofenac gel locally over tender ribs TID",
    adjuvant: "Local Warm Heating Pad (15 mins BID) + Gentle Pectoral Stretching",
    duration: "3 Days (Acute Course) — Re-evaluate if localized pain persists > 7 days",
    labs: "Resting 12-lead Electrocardiogram (ECG) to definitively exclude acute coronary syndrome in patients >= 35 yrs.",
    guideline: "American Academy of Family Physicians (AAFP) 2024 Guidelines on Non-Cardiac Chest Pain & WHO Model Formulary",
    advice: "Avoid heavy chest lifting or twisting, apply local heat, practice diaphragmatic breathing, and maintain upright posture.",
    emergencySigns: "Crushing retrosternal chest pressure, radiation to jaw/left shoulder, shortness of breath, or cold sweating (Call 108/911 immediately)."
  },
  upper_gi: {
    disease: "Acute Gastritis / Gastroesophageal Reflux Disease (GERD)",
    icd10: "ICD-10: K29.70 (Gastritis, unspecified, without bleeding)",
    confidence: "93%",
    triage: "LOW",
    triageColor: "#30d158",
    redFlags: "Negative for hematemesis, melena, involuntary weight loss, dysphagia, or persistent vomiting.",
    differentials: [
      { name: "Acute Gastritis / Acid Peptic Disease", prob: "93%", type: "Primary Suspect" },
      { name: "Gastroesophageal Reflux Disease (GERD)", prob: "72%", type: "Co-occurring" },
      { name: "Non-Ulcer Functional Dyspepsia", prob: "19%", type: "Differential" }
    ],
    drug: "Tab. Pantoprazole 40mg + Antacid Suspension (Magaldrate + Simethicone)",
    dosage: "Pantoprazole 40mg PO OD 30 mins before breakfast; 10ml Antacid PO 1 hr after meals PRN",
    adjuvant: "Bland Gastrointestinal Diet (BRAT: Bananas, Rice, Applesauce, Toast)",
    duration: "3 Days (Initial Acid Suppression)",
    labs: "H. pylori Stool Antigen Test & Complete Blood Count (CBC) if symptoms recur beyond 7 days.",
    guideline: "American College of Gastroenterology (ACG) Clinical Guidelines for Management of GERD & Dyspepsia",
    advice: "Eat smaller frequent meals, avoid citrus, tomato, spices, and caffeine. Do not lie supine within 3 hours after eating.",
    emergencySigns: "Coffee-ground vomiting, black tarry stools (melena), severe sudden abdominal rigidity, or intractable vomiting."
  },
  lower_gi: {
    disease: "Acute Viral Gastroenteritis / Spasmodic Intestinal Colic",
    icd10: "ICD-10: A08.4 (Viral intestinal infection, unspecified)",
    confidence: "91%",
    triage: "LOW",
    triageColor: "#30d158",
    redFlags: "Negative for high toxic fever (>103°F), gross rectal bleeding, severe hypovolemic shock, or peritoneal signs.",
    differentials: [
      { name: "Acute Viral Gastroenteritis (Norovirus/Rotavirus)", prob: "91%", type: "Primary Suspect" },
      { name: "Bacterial Enteritis / Food-Borne Illness", prob: "24%", type: "Differential" },
      { name: "Irritable Bowel Syndrome (IBS-D Acute Flare)", prob: "15%", type: "Differential" }
    ],
    drug: "Oral Rehydration Salts (WHO Formula ORS) + Tab. Dicyclomine 10mg",
    dosage: "Dissolve 1 ORS sachet in 1L clean water; drink 200ml after each loose stool. Dicyclomine 10mg PO PRN for severe colic",
    adjuvant: "Probiotic (Saccharomyces boulardii 250mg) PO BID for gut flora restoration",
    duration: "2–3 Days (Hydration Recovery Phase)",
    labs: "Stool Routine Examination & Serum Electrolytes strictly if dehydration signs (dry mucous membranes, sunken eyes) appear.",
    guideline: "World Health Organization (WHO) Standard Protocol for Management of Diarrheal Disease & ACG Guidelines",
    advice: "Prioritize aggressive fluid and electrolyte intake. Avoid dairy, high-sugar drinks, and fatty meals. Follow BRAT diet.",
    emergencySigns: "Signs of severe dehydration (no urination >8 hrs, dizziness on standing), bloody stools, or persistent high fever."
  },
  left_arm: {
    disease: "Rotator Cuff Tendinopathy / Acute Subacromial Impingement",
    icd10: "ICD-10: M75.10 (Rotator cuff syndrome of left shoulder)",
    confidence: "88%",
    triage: "LOW",
    triageColor: "#30d158",
    redFlags: "Negative for ischemic left arm radiculopathy, chest pain, traumatic shoulder dislocation, or neurovascular compromise.",
    differentials: [
      { name: "Rotator Cuff Tendinopathy / Supraspinatus Strain", prob: "88%", type: "Primary Suspect" },
      { name: "Subacromial Bursitis", prob: "35%", type: "Differential" },
      { name: "Cervical Radiculopathy (C5–C6 nerve root)", prob: "14%", type: "Differential" }
    ],
    drug: "Tab. Aceclofenac 100mg + Gel Diclofenac 1.16%",
    dosage: "Aceclofenac 100mg PO BID after meals; apply Diclofenac gel over subacromial region TID",
    adjuvant: "Cryotherapy (Ice pack 15 mins TID) + Arm Sling Support for first 24 hrs",
    duration: "3 Days (Acute Anti-inflammatory Stage)",
    labs: "Shoulder Plain Radiograph (X-Ray AP/Axillary) only if traumatic fall or calcific tendonitis suspected.",
    guideline: "American Academy of Orthopaedic Surgeons (AAOS) Clinical Practice Guideline on Rotator Cuff Conditions",
    advice: "Avoid overhead lifting and sleeping on affected shoulder. Perform gentle Codman's pendulum exercises after day 2.",
    emergencySigns: "Sudden inability to lift arm, loss of radial pulse, blue discoloration of fingers, or radiating pain with chest pressure."
  },
  right_arm: {
    disease: "Lateral Epicondylitis (Tennis Elbow) / Extensor Tendon Overuse",
    icd10: "ICD-10: M77.11 (Lateral epicondylitis, right elbow)",
    confidence: "90%",
    triage: "LOW",
    triageColor: "#30d158",
    redFlags: "Negative for elbow joint effusion, septic arthritis, radial nerve motor deficit, or acute fracture.",
    differentials: [
      { name: "Lateral Epicondylitis (Extensor Tendinopathy)", prob: "90%", type: "Primary Suspect" },
      { name: "Radial Tunnel Syndrome", prob: "18%", type: "Differential" },
      { name: "Cervical Radiculopathy (C6–C7)", prob: "11%", type: "Differential" }
    ],
    drug: "Tab. Aceclofenac 100mg + Paracetamol 325mg + Topical NSAID",
    dosage: "1 tablet PO BID after food; apply topical NSAID gel locally over lateral elbow epicondyle TID",
    adjuvant: "Forearm Counterforce Brace (Epicondyle Strap) placed 2-3 cm distal to elbow joint",
    duration: "3 Days (Acute Pain Control)",
    labs: "Ultrasound Soft Tissue or X-Ray only indicated if symptoms fail conservative therapy after 4 weeks.",
    guideline: "British Association of Sports and Exercise Medicine (BASEM) & AAOS Musculoskeletal Overuse Protocols",
    advice: "Apply ice massage for 10 minutes post-activity, use ergonomic mouse/keyboard padding, and perform eccentric wrist extensor stretches.",
    emergencySigns: "Elbow erythema with severe heat and swelling (suspected septic bursitis) or numbness in fingers."
  },
  lower_spine: {
    disease: "Acute Mechanical Lumbosacral Back Strain (Non-Specific LBP)",
    icd10: "ICD-10: M54.50 (Low back pain, unspecified)",
    confidence: "95%",
    triage: "LOW",
    triageColor: "#30d158",
    redFlags: "Negative for Cauda Equina Syndrome (no bowel/bladder incontinence, no saddle anesthesia, no progressive motor weakness).",
    differentials: [
      { name: "Acute Mechanical Lumbar Muscular Strain", prob: "95%", type: "Primary Suspect" },
      { name: "Lumbar Disc Herniation with Radiculopathy", prob: "20%", type: "Differential" },
      { name: "Facet Joint Arthropathy", prob: "12%", type: "Differential" }
    ],
    drug: "Tab. Thiocolchicoside 4mg + Aceclofenac 100mg",
    dosage: "1 tablet PO BID after food (Provides muscle relaxation and anti-inflammatory relief)",
    adjuvant: "Alternating Warm/Cold Compress (15 mins each) + Lumbar Support Pillow",
    duration: "3 Days (Initial Muscular Spasm Relief)",
    labs: "Lumbosacral Spine X-Ray / MRI strictly NOT recommended in first 4–6 weeks unless red flags present.",
    guideline: "American College of Physicians (ACP) & NICE Clinical Guideline [NG59] for Non-Specific Low Back Pain",
    advice: "Avoid strict bed rest; light walking promotes blood flow. Maintain neutral spine posture and use firm mattress.",
    emergencySigns: "Loss of bowel or bladder control (Cauda Equina emergency), progressive foot drop, or saddle area numbness."
  },
  legs_joints: {
    disease: "Acute Knee Joint Arthralgia / Patellofemoral Strain",
    icd10: "ICD-10: M25.561 (Pain in right knee) / M25.562 (Pain in left knee)",
    confidence: "92%",
    triage: "LOW",
    triageColor: "#30d158",
    redFlags: "Ottawa Knee Rules Negative: Ability to bear weight 4 steps, no isolated patellar point tenderness, age < 55 yrs.",
    differentials: [
      { name: "Patellofemoral Pain Syndrome / Ligamentous Strain", prob: "92%", type: "Primary Suspect" },
      { name: "Early Medial Meniscal Strain", prob: "25%", type: "Differential" },
      { name: "Acute Gouty Arthritis (if hyperuricemic)", prob: "12%", type: "Differential" }
    ],
    drug: "R.I.C.E. Protocol + Tab. Paracetamol 650mg",
    dosage: "1 tablet PO q8h PRN after meals for pain; apply cold pack 15 mins TID with compression crepe bandage",
    adjuvant: "Elastic Knee Brace for patellar stabilization during walking",
    duration: "3 Days (Acute Rest Phase)",
    labs: "Serum Uric Acid & ESR/CRP only if monoarticular hot swelling with erythema (to exclude Gout / Septic Arthritis).",
    guideline: "Ottawa Knee Rules & European League Against Rheumatism (EULAR) Musculoskeletal Pain Guidelines",
    advice: "Elevate leg above heart level when resting, avoid deep squats and high-impact running, apply ice packs.",
    emergencySigns: "Inability to bear any weight for 4 steps, visible deformity, or joint effusion with fever."
  },
  skin: {
    disease: "Acute Allergic Urticaria / Cutaneous Contact Dermatitis",
    icd10: "ICD-10: L50.0 (Allergic urticaria)",
    confidence: "96%",
    triage: "LOW",
    triageColor: "#30d158",
    redFlags: "Negative for Systemic Anaphylaxis (no airway angioedema, no stridor, no wheezing, no hypotensive shock).",
    differentials: [
      { name: "Acute Allergic Urticaria (Hives)", prob: "96%", type: "Primary Suspect" },
      { name: "Allergic Contact Dermatitis", prob: "38%", type: "Differential" },
      { name: "Viral Exanthem / Drug Reaction", prob: "14%", type: "Differential" }
    ],
    drug: "Tab. Cetirizine 10mg + Calamine Topical Lotion",
    dosage: "Cetirizine 10mg PO OD at bedtime; apply Calamine lotion topically over pruritic skin plaques q6h",
    adjuvant: "Cold Water Compress + Oatmeal Bath for soothing cutaneous flare",
    duration: "3 Days (Antihistaminic Course)",
    labs: "Serum Total IgE & Complete Blood Count (CBC with Absolute Eosinophil Count) if urticaria persists > 6 weeks.",
    guideline: "EAACI / GA²LEN / WAO International Consensus Guideline for Urticaria Management",
    advice: "Wear loose cotton clothing, avoid hot showers and rubbing skin. Identify and discontinue contact allergens or suspect foods.",
    emergencySigns: "Lip/tongue/throat swelling (angioedema), difficulty breathing, hoarseness, dizziness, or generalized flushing."
  }
};

export default function LandingPage() {
  const router = useRouter();
  const [modal, setModal] = useState(null);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [form, setForm] = useState({ name: "", email: "", password: "", confirmPassword: "" });
  const [activeFeatureTab, setActiveFeatureTab] = useState("vitals");
  const [demoRegion, setDemoRegion] = useState({
    regionId: "chest",
    regionName: "Chest, Heart & Lungs",
    symptomText: "Chest tightness, burning sensation, cough with phlegm and mild breathlessness"
  });
  const [demoVitals, setDemoVitals] = useState({
    news2_score: 0,
    risk_level: "NORMAL",
    clinical_action: "Vital parameters within stable physiological baseline. Routine observation recommended.",
    color: "#30d158",
    alerts: [],
    breakdown: {
      systolic_bp: { value: 120, score: 0 },
      heart_rate: { value: 72, score: 0 },
      spo2: { value: 98, score: 0 },
      temperature: { value: 98.6, score: 0 }
    }
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
    setError("");
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");
    if (!form.email || !form.password) { setError("Please fill in all fields."); return; }
    setLoading(true);
    try {
      await loginUser(form.email, form.password);
      setSuccess("Welcome back! Redirecting to clinical dashboard...");
      await new Promise(r => setTimeout(r, 600));
      router.push("/clinic");
    } catch (err) {
      setError(err?.response?.data?.detail || "Login failed. Please check your credentials.");
    } finally {
      setLoading(false);
    }
  };

  const handleSignup = async (e) => {
    e.preventDefault();
    setError("");
    if (!form.name || !form.email || !form.password) { setError("Please fill in all fields."); return; }
    if (form.password.length < 8) { setError("Password must be at least 8 characters."); return; }
    if (form.password !== form.confirmPassword) { setError("Passwords do not match."); return; }
    setLoading(true);
    try {
      await registerUser(form.name, form.email, form.password, "patient");
      setSuccess("Account created successfully! Redirecting...");
      await new Promise(r => setTimeout(r, 700));
      router.push("/clinic");
    } catch (err) {
      setError(err?.response?.data?.detail || "Registration failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const [forgotForm, setForgotForm] = useState({ email: "", newPassword: "", confirmNewPassword: "" });
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const renderEyeIcon = (shown) => (
    shown ? (
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24" />
        <line x1="1" y1="1" x2="23" y2="23" />
      </svg>
    ) : (
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
        <circle cx="12" cy="12" r="3" />
      </svg>
    )
  );

  const handleForgotPassword = async (e) => {
    e.preventDefault();
    setError("");
    if (!forgotForm.email || !forgotForm.newPassword) { setError("Please fill in all required fields."); return; }
    if (forgotForm.newPassword.length < 8) { setError("Password must be at least 8 characters."); return; }
    if (forgotForm.newPassword !== forgotForm.confirmNewPassword) { setError("Passwords do not match."); return; }
    setLoading(true);
    try {
      await forgotPassword(forgotForm.email, forgotForm.newPassword);
      setSuccess("Password updated! Redirecting to clinic...");
      await new Promise(r => setTimeout(r, 700));
      router.push("/clinic");
    } catch (err) {
      setError(err?.response?.data?.detail || "Reset failed. Check email address.");
    } finally {
      setLoading(false);
    }
  };

  const closeModal = () => {
    setModal(null);
    setError("");
    setSuccess("");
    setForm({ name: "", email: "", password: "", confirmPassword: "" });
    setForgotForm({ email: "", newPassword: "", confirmNewPassword: "" });
  };

  return (
    <>
      <style>{css}</style>
      <div className="bg-blobs">
        <div className="blob blob1" />
        <div className="blob blob2" />
        <div className="blob blob3" />
        <div className="blob blob4" />
      </div>
      <div className="grid-overlay" />

      <div className="page">
        {/* Navbar */}
        <nav className="navbar">
          <div className="logo" onClick={() => router.push("/")}>
            <div className="logo-icon">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
                <path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/>
                <path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/>
                <circle cx="20" cy="10" r="2"/>
              </svg>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 7 }}>
              <span>Med<span style={{ color: ACCENT }}>AI</span></span>
              <span style={{ fontSize: 10.5, fontWeight: 800, padding: "2px 7px", borderRadius: 7, background: "rgba(59,126,255,0.18)", color: "#93c5fd", border: "1px solid rgba(59,126,255,0.35)", letterSpacing: "0.04em" }}>
                2.0
              </span>
            </div>
          </div>

          <div className="nav-links">
            <span className="nav-link" onClick={() => document.getElementById('pipeline')?.scrollIntoView({ behavior: 'smooth' })}>
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>
              10-Agent Pipeline
            </span>
            <span className="nav-link" onClick={() => document.getElementById('features')?.scrollIntoView({ behavior: 'smooth' })}>
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/></svg>
              Features
            </span>
            <span className="nav-link" onClick={() => document.getElementById('simulator')?.scrollIntoView({ behavior: 'smooth' })}>
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polygon points="5 3 19 12 5 21 5 3"/></svg>
              Interactive Demo
            </span>
            <span className="nav-link" onClick={() => document.getElementById('reviews')?.scrollIntoView({ behavior: 'smooth' })}>
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
              Reviews
            </span>
          </div>

          <div className="nav-btns">
            <button className="btn btn-secondary" onClick={() => { closeModal(); setModal("login"); }}>
              Sign In
            </button>
            <button className="btn btn-primary" onClick={() => { closeModal(); setModal("signup"); }}>
              Launch Clinic Free →
            </button>
          </div>

          <button className="hamburger" onClick={() => setMobileMenuOpen(v => !v)} aria-label="Toggle navigation">
            <span /><span /><span />
          </button>
        </nav>

        {/* Mobile Menu */}
        <div className={`mobile-nav-overlay${mobileMenuOpen ? " open" : ""}`}>
          <button onClick={() => setMobileMenuOpen(false)} style={{ position: "absolute", top: 22, right: 22, background: "rgba(255,255,255,0.08)", border: "none", borderRadius: "50%", width: 40, height: 40, color: TEXT, cursor: "pointer", fontSize: 18, display: "flex", alignItems: "center", justifyContent: "center" }}>✕</button>
          <span className="mobile-nav-link" onClick={() => { setMobileMenuOpen(false); document.getElementById('pipeline')?.scrollIntoView({ behavior: 'smooth' }); }}>10-Agent Pipeline</span>
          <span className="mobile-nav-link" onClick={() => { setMobileMenuOpen(false); document.getElementById('features')?.scrollIntoView({ behavior: 'smooth' }); }}>Features</span>
          <span className="mobile-nav-link" onClick={() => { setMobileMenuOpen(false); document.getElementById('simulator')?.scrollIntoView({ behavior: 'smooth' }); }}>Interactive Demo</span>
          <span className="mobile-nav-link" onClick={() => { setMobileMenuOpen(false); document.getElementById('reviews')?.scrollIntoView({ behavior: 'smooth' }); }}>Reviews</span>
          <div style={{ display: "flex", flexDirection: "column", gap: 12, width: "100%", maxWidth: 300, marginTop: 16 }}>
            <button className="btn btn-secondary btn-full" onClick={() => { setMobileMenuOpen(false); closeModal(); setModal("login"); }}>Sign In</button>
            <button className="btn btn-primary btn-full" onClick={() => { setMobileMenuOpen(false); closeModal(); setModal("signup"); }}>Launch Clinic Free</button>
          </div>
        </div>

        {/* Hero */}
        <section className="hero">
          <div className="hero-badge">
            <span className="badge-pulse" />
            <span>Multi-Agent Clinical Intelligence System</span>
          </div>

          <h1 className="hero-title">
            Autonomous Medical AI<br />
            <span className="hero-gradient">Doctor & Treatment Engine</span>
          </h1>

          <p className="hero-subtitle">
            Experience next-generation clinical diagnosis powered by 10 collaborating AI agents. Featuring adaptive Dr. MedAI inquiry, standardized 2–3 day treatment plans, selective lab tests, and multilingual voice consults.
          </p>

          <div className="hero-cta">
            <button className="btn btn-glow" onClick={() => router.push("/clinic")}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
              </svg>
              Start Clinical Consultation
            </button>
            <button className="btn btn-nature btn-lg" onClick={() => router.push("/natural-health")}>
              🌿 Natural Healthy Lifestyle
            </button>
            <button className="btn btn-secondary btn-lg" onClick={() => {
              const el = document.getElementById('simulator');
              el?.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polygon points="5 3 19 12 5 21 5 3"/></svg>
              Live Vitals Demo
            </button>
          </div>

          <div className="hero-stats-bar">
            <div className="stat-box">
              <div className="stat-num">50+</div>
              <div className="stat-label">Mapped Disease Profiles</div>
            </div>
            <div className="stat-box">
              <div className="stat-num">10</div>
              <div className="stat-label">Specialized Clinical Agents</div>
            </div>
            <div className="stat-box">
              <div className="stat-num">2–3 Days</div>
              <div className="stat-label">Precision Treatment Duration</div>
            </div>
            <div className="stat-box">
              <div className="stat-num">100%</div>
              <div className="stat-label">WHO & AAFP Guideline Aligned</div>
            </div>
          </div>
        </section>

        {/* Live Vitals & NEWS2 Risk Evaluator */}
        <section id="simulator" className="sim-section" style={{ paddingTop: 20, paddingBottom: 40 }}>
          <div className="sim-card" style={{ border: "1px solid rgba(59,126,255,0.3)", background: "linear-gradient(145deg, rgba(59,126,255,0.06) 0%, rgba(3,7,18,0.95) 100%)", borderRadius: 24, padding: "28px 32px" }}>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 14, marginBottom: 24 }}>
              <div>
                <div style={{ fontSize: 11.5, fontWeight: 700, color: SUCCESS, letterSpacing: "0.08em", textTransform: "uppercase", display: "flex", alignItems: "center", gap: 6 }}>
                  <span style={{ width: 8, height: 8, borderRadius: "50%", background: SUCCESS, display: "inline-block", animation: "pulse 1.5s infinite" }} />
                  LIVE PHYSIOLOGICAL MONITORING
                </div>
                <div style={{ fontSize: 25, fontWeight: 800, color: TEXT, letterSpacing: "-0.5px" }}>
                  🫀 Live Vitals &amp; NEWS2 Risk Evaluator
                </div>
                <div style={{ fontSize: 13, color: TEXT2, marginTop: 4 }}>Royal College of Physicians NEWS2 Scoring · Real-time Clinical Escalation Protocol</div>
              </div>
              <button
                style={{ display: "inline-flex", alignItems: "center", gap: 8, background: "linear-gradient(135deg,#16a34a,#059669)", border: "none", color: "white", borderRadius: 12, padding: "10px 20px", fontSize: 13.5, fontWeight: 700, cursor: "pointer", fontFamily: "inherit", boxShadow: "0 4px 16px rgba(22,163,74,0.4)", transition: "all 0.2s" }}
                onClick={() => router.push("/natural-health")}
              >
                🌿 Natural Healthy Lifestyle
              </button>
            </div>

            {/* LIVE VITALS & NEWS2 PANEL */}
            {activeFeatureTab === "vitals" && (
              <div style={{ display: "flex", flexDirection: "column", gap: 20, animation: "fadeUp 0.35s ease" }}>
                <VitalsPanel
                  lang="en"
                  onVitalsEvaluated={(vit) => setDemoVitals(vit)}
                />

                {/* SELF-CONTAINED CLINICAL OUTPUT: Vitals */}
                <div style={{ background: "rgba(48,209,88,0.05)", border: "1px solid rgba(48,209,88,0.25)", borderRadius: 18, padding: 22, display: "flex", flexDirection: "column", gap: 16 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: 10, borderBottom: "1px solid rgba(255,255,255,0.07)", paddingBottom: 12 }}>
                    <div>
                      <div style={{ fontSize: 11, fontWeight: 700, color: SUCCESS, letterSpacing: "0.05em", textTransform: "uppercase", marginBottom: 3 }}>
                        PHYSIOLOGICAL EARLY WARNING EVALUATION (ROYAL COLLEGE OF PHYSICIANS)
                      </div>
                      <div style={{ fontSize: 22, fontWeight: 800, color: TEXT, display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
                        <span>NEWS2 Score: {demoVitals?.news2_score ?? 0}</span>
                        <span style={{ fontSize: 11, fontWeight: 800, padding: "3px 10px", borderRadius: 12, background: demoVitals?.risk_level === "HIGH" ? "rgba(255,69,58,0.15)" : demoVitals?.risk_level === "MEDIUM" ? "rgba(255,214,10,0.15)" : "rgba(48,209,88,0.15)", color: demoVitals?.color || SUCCESS, border: `1px solid ${demoVitals?.color || SUCCESS}` }}>
                          ● {demoVitals?.risk_level || "NORMAL"} RISK
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Clinical Action Banner */}
                  <div style={{ background: "rgba(0,0,0,0.35)", padding: 16, borderRadius: 14, border: `1px solid ${BORDER}` }}>
                    <div style={{ fontSize: 11, fontWeight: 700, color: demoVitals?.color || SUCCESS, textTransform: "uppercase", marginBottom: 4 }}>
                      🏥 CLINICAL ESCALATION PROTOCOL
                    </div>
                    <div style={{ fontSize: 14, fontWeight: 600, color: TEXT, lineHeight: 1.5 }}>
                      {demoVitals?.clinical_action || "Vital parameters within stable physiological baseline."}
                    </div>
                    {demoVitals?.alerts?.length > 0 && (
                      <div style={{ marginTop: 8, padding: "8px 12px", borderRadius: 8, background: "rgba(255,69,58,0.1)", border: "1px solid rgba(255,69,58,0.3)", color: "#ff453a", fontSize: 12, fontWeight: 700 }}>
                        ⚠️ {demoVitals.alerts.join(" | ")}
                      </div>
                    )}
                  </div>

                  {/* Parameters Grid */}
                  <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(140px, 1fr))", gap: 10 }}>
                    <div style={{ background: "rgba(0,0,0,0.3)", padding: "10px 12px", borderRadius: 10, border: `1px solid ${BORDER}` }}>
                      <div style={{ fontSize: 10, color: TEXT3, fontWeight: 700 }}>BP (SYS/DIA)</div>
                      <div style={{ fontSize: 14, fontWeight: 700, color: TEXT }}>{demoVitals?.recorded_vitals?.sbp || 120} / {demoVitals?.recorded_vitals?.dbp || 80} mmHg</div>
                    </div>
                    <div style={{ background: "rgba(0,0,0,0.3)", padding: "10px 12px", borderRadius: 10, border: `1px solid ${BORDER}` }}>
                      <div style={{ fontSize: 10, color: TEXT3, fontWeight: 700 }}>HEART RATE</div>
                      <div style={{ fontSize: 14, fontWeight: 700, color: TEXT }}>{demoVitals?.recorded_vitals?.hr || 72} bpm</div>
                    </div>
                    <div style={{ background: "rgba(0,0,0,0.3)", padding: "10px 12px", borderRadius: 10, border: `1px solid ${BORDER}` }}>
                      <div style={{ fontSize: 10, color: TEXT3, fontWeight: 700 }}>OXYGEN (SpO2)</div>
                      <div style={{ fontSize: 14, fontWeight: 700, color: TEXT }}>{demoVitals?.recorded_vitals?.spo2 || 98}%</div>
                    </div>
                    <div style={{ background: "rgba(0,0,0,0.3)", padding: "10px 12px", borderRadius: 10, border: `1px solid ${BORDER}` }}>
                      <div style={{ fontSize: 10, color: TEXT3, fontWeight: 700 }}>TEMPERATURE</div>
                      <div style={{ fontSize: 14, fontWeight: 700, color: TEXT }}>{demoVitals?.recorded_vitals?.temp || 98.6}°F</div>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </section>

        {/* 10-Agent Architecture Pipeline */}
        <section id="pipeline" className="section">
          <div className="section-heading">
            <div className="section-tag">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>
              Autonomous Reasoning Architecture
            </div>
            <h2 className="section-title">The 10-Agent Clinical Pipeline</h2>
            <p className="section-sub">
              Unlike simplistic black-box AI chatbots, our architecture routes patient data through ten specialized agents for clinical safety, evidence cross-referencing, and risk triage.
            </p>
          </div>

          <div className="agent-grid">
            {AGENT_PIPELINE.map((agent, i) => (
              <div className="agent-node" key={i}>
                <div className="agent-num">AGENT {agent.num}</div>
                <div style={{ fontSize: 28, marginBottom: 8 }}>{agent.icon}</div>
                <div className="agent-title">{agent.name}</div>
                <div className="agent-role">{agent.role}</div>
              </div>
            ))}
          </div>
        </section>

        {/* Features Section */}
        <section id="features" className="section">
          <div className="section-heading">
            <div className="section-tag">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>
              Clinical Capabilities
            </div>
            <h2 className="section-title">Built for Real Clinical Safety</h2>
            <p className="section-sub">
              Engineered with guideline protocols, red-flag screening, and comprehensive pharmacology checks.
            </p>
          </div>

          <div className="features-grid">
            {FEATURES.map((f, idx) => (
              <div className="feature-card" key={idx} style={{ background: f.grad }}>
                <div className="feature-icon">{f.icon}</div>
                <div className="feature-title">{f.title}</div>
                <div className="feature-desc">{f.desc}</div>
                <div className="feature-badge">{f.badge}</div>
              </div>
            ))}
          </div>
        </section>

        {/* How It Works */}
        <section className="section" style={{ paddingTop: 20 }}>
          <div className="section-heading">
            <div className="section-tag">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
              Patient Journey
            </div>
            <h2 className="section-title">How It Works in 4 Steps</h2>
            <p className="section-sub">
              From symptom input to evidence-backed treatment in under 5 seconds.
            </p>
          </div>

          <div className="steps">
            {STEPS.map((s, idx) => (
              <div className="step-card" key={idx}>
                <div className="step-num">{s.icon}</div>
                <div className="step-title">{s.title}</div>
                <div className="step-desc">{s.desc}</div>
              </div>
            ))}
          </div>
        </section>

        {/* Reviews */}
        <section id="reviews" className="section">
          <div className="section-heading">
            <div className="section-tag">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
              Verified Feedback
            </div>
            <h2 className="section-title">Trusted by Patients & Reviewers</h2>
            <p className="section-sub">
              Read how our clinical system delivers safety, speed, and precision in real healthcare scenarios.
            </p>
          </div>

          <div className="testi-grid">
            {TESTIMONIALS.map((t, idx) => (
              <div className="testi-card" key={idx}>
                <div className="testi-stars">{t.stars}</div>
                <div className="testi-text">{t.text}</div>
                <div className="testi-author">{t.author}</div>
                <div className="testi-role">{t.role}</div>
              </div>
            ))}
          </div>
        </section>

        {/* CTA Section */}
        <section className="cta-section">
          <div className="cta-box">
            <div style={{ display: "inline-flex", alignItems: "center", gap: 8, background: "rgba(59,126,255,0.15)", padding: "6px 16px", borderRadius: 100, fontSize: 12, fontWeight: 700, color: "#93c5fd", marginBottom: 20 }}>
              🩺 Clinical AI Ready For Demonstration
            </div>
            <h2 className="cta-title">Ready for Your Clinical AI Consultation?</h2>
            <p className="cta-sub">
              Access your personal AI doctor right now. No waiting rooms, no credit card required, available 24/7 in English, Tamil, and Hindi.
            </p>
            <div style={{ display: "flex", gap: 14, justifyContent: "center", flexWrap: "wrap" }}>
              <button className="btn btn-glow" onClick={() => router.push("/clinic")}>
                Launch AI Doctor Now →
              </button>
              <button className="btn btn-nature" onClick={() => router.push("/natural-health")}>
                🌿 Natural Healthy Lifestyle
              </button>
              <button className="btn btn-secondary btn-lg" onClick={() => { closeModal(); setModal("signup"); }}>
                Create Free Account
              </button>
            </div>
          </div>
        </section>

        {/* Footer */}
        <footer className="footer">
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div className="logo-icon" style={{ width: 28, height: 28, borderRadius: 8 }}>
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.4"><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg>
            </div>
            <span style={{ fontWeight: 700, color: TEXT }}>myDoctor Clinical AI</span>
            <span style={{ color: TEXT3 }}>© 2026. All rights reserved.</span>
          </div>

          <div className="footer-links">
            <span className="footer-link" onClick={() => router.push("/clinic")}>Clinic Dashboard</span>
            <span className="footer-link" onClick={() => router.push("/natural-health")} style={{ color: "#4ade80" }}>🌿 Natural Health</span>
            <span className="footer-link" onClick={() => document.getElementById('features')?.scrollIntoView({ behavior: 'smooth' })}>Guidelines</span>
            <span className="footer-link" onClick={() => { closeModal(); setModal("login"); }}>Sign In</span>
          </div>
        </footer>
      </div>

      {/* Auth Modal: Sign In / Sign Up / Forgot Password */}
      {modal && (
        <div className="modal-overlay" onClick={closeModal}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <button className="modal-close" onClick={closeModal}>✕</button>

            {modal === "login" && (
              <form onSubmit={handleLogin}>
                <div className="modal-title">Sign In</div>
                <div className="modal-sub">Access your personal clinical consultation history</div>

                {error && <div className="alert alert-error">⚠️ {error}</div>}
                {success && <div className="alert alert-success">✓ {success}</div>}

                <div className="input-group">
                  <label className="input-label">Email Address</label>
                  <input className="input" type="email" name="email" placeholder="doctor@example.com" value={form.email} onChange={handleChange} autoFocus />
                </div>

                <div className="input-group">
                  <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 7 }}>
                    <label className="input-label" style={{ marginBottom: 0 }}>Password</label>
                    <span onClick={() => { setError(""); setSuccess(""); setModal("forgot"); }} style={{ fontSize: 11.5, color: ACCENT, cursor: "pointer", fontWeight: 600 }}>
                      Forgot?
                    </span>
                  </div>
                  <div className="pw-input-wrap">
                    <input
                      className="input"
                      type={showPassword ? "text" : "password"}
                      name="password"
                      placeholder="••••••••"
                      value={form.password}
                      onChange={handleChange}
                      required
                    />
                    <button
                      type="button"
                      className="pw-toggle-btn"
                      onClick={() => setShowPassword(!showPassword)}
                      aria-label={showPassword ? "Hide password" : "Show password"}
                    >
                      {renderEyeIcon(showPassword)}
                    </button>
                  </div>
                </div>

                <button className="btn btn-primary btn-full btn-lg" type="submit" disabled={loading} style={{ marginTop: 10 }}>
                  {loading ? "Authenticating..." : "Sign In to Clinic →"}
                </button>

                <div className="modal-footer">
                  Don't have an account? <span onClick={() => { setError(""); setSuccess(""); setModal("signup"); }}>Create free account</span>
                </div>
              </form>
            )}

            {modal === "signup" && (
              <form onSubmit={handleSignup}>
                <div className="modal-title">Create Account</div>
                <div className="modal-sub">Start your confidential AI medical consultations</div>

                {error && <div className="alert alert-error">⚠️ {error}</div>}
                {success && <div className="alert alert-success">✓ {success}</div>}

                <div className="input-group">
                  <label className="input-label">Full Name</label>
                  <input className="input" type="text" name="name" placeholder="John Doe" value={form.name} onChange={handleChange} autoFocus required />
                </div>

                <div className="input-group">
                  <label className="input-label">Email Address</label>
                  <input className="input" type="email" name="email" placeholder="john@example.com" value={form.email} onChange={handleChange} required />
                </div>

                <div className="pw-grid input-group">
                  <div>
                    <label className="input-label">Password</label>
                    <div className="pw-input-wrap">
                      <input
                        className="input"
                        type={showPassword ? "text" : "password"}
                        name="password"
                        placeholder="Min 8 chars"
                        value={form.password}
                        onChange={handleChange}
                        required
                      />
                      <button
                        type="button"
                        className="pw-toggle-btn"
                        onClick={() => setShowPassword(!showPassword)}
                        aria-label={showPassword ? "Hide password" : "Show password"}
                      >
                        {renderEyeIcon(showPassword)}
                      </button>
                    </div>
                  </div>
                  <div>
                    <label className="input-label">Confirm Password</label>
                    <div className="pw-input-wrap">
                      <input
                        className="input"
                        type={showConfirmPassword ? "text" : "password"}
                        name="confirmPassword"
                        placeholder="Repeat password"
                        value={form.confirmPassword}
                        onChange={handleChange}
                        required
                      />
                      <button
                        type="button"
                        className="pw-toggle-btn"
                        onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                        aria-label={showConfirmPassword ? "Hide confirm password" : "Show confirm password"}
                      >
                        {renderEyeIcon(showConfirmPassword)}
                      </button>
                    </div>
                  </div>
                </div>

                <button className="btn btn-primary btn-full btn-lg" type="submit" disabled={loading} style={{ marginTop: 10 }}>
                  {loading ? "Creating Account..." : "Create Account & Start →"}
                </button>

                <div className="modal-footer">
                  Already have an account? <span onClick={() => { setError(""); setSuccess(""); setModal("login"); }}>Sign in</span>
                </div>
              </form>
            )}

            {modal === "forgot" && (
              <form onSubmit={handleForgotPassword}>
                <div className="modal-title">Reset Password</div>
                <div className="modal-sub">Enter your email and new password to restore access</div>

                {error && <div className="alert alert-error">⚠️ {error}</div>}
                {success && <div className="alert alert-success">✓ {success}</div>}

                <div className="input-group">
                  <label className="input-label">Registered Email</label>
                  <input className="input" type="email" placeholder="your@email.com" value={forgotForm.email} onChange={e => setForgotForm({ ...forgotForm, email: e.target.value })} autoFocus required />
                </div>

                <div className="pw-grid input-group">
                  <div>
                    <label className="input-label">New Password</label>
                    <div className="pw-input-wrap">
                      <input
                        className="input"
                        type={showPassword ? "text" : "password"}
                        placeholder="Min 8 chars"
                        value={forgotForm.newPassword}
                        onChange={e => setForgotForm({ ...forgotForm, newPassword: e.target.value })}
                        required
                      />
                      <button
                        type="button"
                        className="pw-toggle-btn"
                        onClick={() => setShowPassword(!showPassword)}
                        aria-label={showPassword ? "Hide new password" : "Show new password"}
                      >
                        {renderEyeIcon(showPassword)}
                      </button>
                    </div>
                  </div>
                  <div>
                    <label className="input-label">Confirm New Password</label>
                    <div className="pw-input-wrap">
                      <input
                        className="input"
                        type={showConfirmPassword ? "text" : "password"}
                        placeholder="Repeat password"
                        value={forgotForm.confirmNewPassword}
                        onChange={e => setForgotForm({ ...forgotForm, confirmNewPassword: e.target.value })}
                        required
                      />
                      <button
                        type="button"
                        className="pw-toggle-btn"
                        onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                        aria-label={showConfirmPassword ? "Hide confirm new password" : "Show confirm new password"}
                      >
                        {renderEyeIcon(showConfirmPassword)}
                      </button>
                    </div>
                  </div>
                </div>

                <button className="btn btn-primary btn-full btn-lg" type="submit" disabled={loading} style={{ marginTop: 10 }}>
                  {loading ? "Updating Password..." : "Save New Password →"}
                </button>

                <div className="modal-footer">
                  Remember your password? <span onClick={() => { setError(""); setSuccess(""); setModal("login"); }}>Back to sign in</span>
                </div>
              </form>
            )}
          </div>
        </div>
      )}
    </>
  );
}
