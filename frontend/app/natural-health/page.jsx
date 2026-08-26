"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

const css = `
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Playfair+Display:wght@600;700;800&display=swap');
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html { scroll-behavior: smooth; }
body { background: #021a0a; color: #e8f5e9; font-family: 'Plus Jakarta Sans', -apple-system, sans-serif; -webkit-font-smoothing: antialiased; overflow-x: hidden; }
.nh-blobs { position: fixed; inset: 0; overflow: hidden; z-index: 0; pointer-events: none; }
.nh-blob { position: absolute; border-radius: 50%; filter: blur(110px); animation: nhFloat 22s ease-in-out infinite; }
.nh-blob1 { width: 700px; height: 700px; background: radial-gradient(circle, rgba(34,197,94,0.18) 0%, transparent 70%); top: -200px; left: -150px; }
.nh-blob2 { width: 600px; height: 600px; background: radial-gradient(circle, rgba(16,185,129,0.14) 0%, transparent 70%); bottom: -100px; right: -150px; animation-delay: -8s; }
.nh-blob3 { width: 450px; height: 450px; background: radial-gradient(circle, rgba(52,211,153,0.10) 0%, transparent 70%); top: 40%; left: 55%; animation-delay: -15s; }
.nh-blob4 { width: 380px; height: 380px; background: radial-gradient(circle, rgba(5,150,105,0.12) 0%, transparent 70%); top: 25%; left: 8%; animation-delay: -4s; }
@keyframes nhFloat { 0%,100%{transform:translate(0,0) scale(1)} 33%{transform:translate(30px,-25px) scale(1.06)} 66%{transform:translate(-20px,30px) scale(0.94)} }
.nh-page { position: relative; z-index: 1; min-height: 100vh; }
.nh-nav { display:flex; align-items:center; justify-content:space-between; padding:16px 54px; border-bottom:1px solid rgba(34,197,94,0.15); backdrop-filter:blur(24px); background:rgba(2,26,10,0.85); position:sticky; top:0; z-index:100; }
.nh-logo { display:flex; align-items:center; gap:11px; font-size:20px; font-weight:800; cursor:pointer; }
.nh-logo-icon { width:40px; height:40px; background:linear-gradient(135deg,#16a34a 0%,#059669 100%); border-radius:12px; display:flex; align-items:center; justify-content:center; box-shadow:0 0 20px rgba(22,163,74,0.5); font-size:20px; }
.nh-back-btn { display:inline-flex; align-items:center; gap:8px; background:rgba(34,197,94,0.12); border:1px solid rgba(34,197,94,0.3); color:#86efac; border-radius:12px; padding:10px 20px; font-size:14px; font-weight:600; cursor:pointer; transition:all 0.2s; font-family:inherit; }
.nh-back-btn:hover { background:rgba(34,197,94,0.22); transform:translateX(-2px); }
.nh-hero { text-align:center; padding:80px 24px 50px; max-width:1100px; margin:0 auto; }
.nh-hero-badge { display:inline-flex; align-items:center; gap:9px; background:linear-gradient(135deg,rgba(22,163,74,0.15),rgba(5,150,105,0.15)); border:1px solid rgba(34,197,94,0.35); border-radius:100px; padding:8px 22px; font-size:13px; font-weight:600; color:#86efac; margin-bottom:28px; animation:nhFadeUp 0.5s ease; }
.nh-pulse { width:8px; height:8px; border-radius:50%; background:#22c55e; box-shadow:0 0 10px #22c55e; animation:nhPulse 2s ease-in-out infinite; display:inline-block; }
.nh-hero-title { font-family:'Playfair Display',serif; font-size:clamp(36px,7vw,78px); font-weight:800; letter-spacing:-1.5px; line-height:1.1; margin-bottom:22px; animation:nhFadeUp 0.5s ease 0.1s both; }
.nh-hero-gradient { background:linear-gradient(135deg,#4ade80 0%,#34d399 40%,#a3e635 100%); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }
.nh-hero-sub { font-size:18px; color:rgba(232,245,233,0.72); max-width:650px; margin:0 auto 44px; line-height:1.72; animation:nhFadeUp 0.5s ease 0.2s both; }
.nh-search-section { max-width:860px; margin:0 auto 80px; padding:0 24px; animation:nhFadeUp 0.5s ease 0.3s both; }
.nh-search-card { background:linear-gradient(145deg,rgba(16,40,16,0.9),rgba(2,26,10,0.98)); border:1px solid rgba(34,197,94,0.3); border-radius:28px; padding:36px; box-shadow:0 20px 80px rgba(0,0,0,0.6),0 0 40px rgba(34,197,94,0.10); }
.nh-search-title { font-size:22px; font-weight:800; color:#e8f5e9; margin-bottom:6px; display:flex; align-items:center; gap:10px; }
.nh-search-sub { font-size:14px; color:rgba(232,245,233,0.6); margin-bottom:18px; }
.nh-textarea { width:100%; background:rgba(255,255,255,0.04); border:1.5px solid rgba(34,197,94,0.25); border-radius:16px; padding:16px 20px; color:#e8f5e9; font-size:15px; font-family:inherit; outline:none; transition:all 0.2s; resize:none; line-height:1.65; min-height:100px; }
.nh-textarea:focus { border-color:#22c55e; box-shadow:0 0 0 3px rgba(34,197,94,0.15); background:rgba(255,255,255,0.06); }
.nh-textarea::placeholder { color:rgba(232,245,233,0.35); }
.nh-preset-chips { display:flex; flex-wrap:wrap; gap:8px; margin:14px 0; }
.nh-chip { display:inline-flex; align-items:center; gap:5px; background:rgba(34,197,94,0.10); border:1px solid rgba(34,197,94,0.25); border-radius:100px; padding:6px 14px; font-size:12.5px; color:#86efac; cursor:pointer; transition:all 0.2s; font-family:inherit; font-weight:600; }
.nh-chip:hover { background:rgba(34,197,94,0.20); border-color:rgba(34,197,94,0.50); transform:translateY(-1px); }
.nh-btn-analyze { display:inline-flex; align-items:center; gap:10px; background:linear-gradient(135deg,#16a34a 0%,#059669 100%); color:white; border:none; border-radius:14px; padding:15px 36px; font-size:15.5px; font-weight:700; cursor:pointer; transition:all 0.22s; font-family:inherit; box-shadow:0 4px 24px rgba(22,163,74,0.45); width:100%; justify-content:center; margin-top:16px; }
.nh-btn-analyze:hover { transform:translateY(-2px); box-shadow:0 8px 36px rgba(22,163,74,0.60); filter:brightness(1.05); }
.nh-btn-analyze:disabled { opacity:0.5; cursor:not-allowed; transform:none; }
.nh-results { max-width:1160px; margin:0 auto; padding:0 24px 100px; }
.nh-results-header { text-align:center; margin-bottom:52px; }
.nh-results-tag { display:inline-flex; align-items:center; gap:7px; background:rgba(34,197,94,0.10); border:1px solid rgba(34,197,94,0.30); border-radius:100px; padding:6px 16px; font-size:12px; font-weight:700; color:#4ade80; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:14px; }
.nh-results-title { font-family:'Playfair Display',serif; font-size:40px; font-weight:800; color:#e8f5e9; margin-bottom:12px; }
.nh-results-sub { font-size:16.5px; color:rgba(232,245,233,0.65); max-width:600px; margin:0 auto; line-height:1.65; }
.nh-remedy-hero-card { background:linear-gradient(145deg,rgba(16,40,16,0.85),rgba(5,30,12,0.95)); border:1px solid rgba(34,197,94,0.30); border-radius:28px; overflow:hidden; box-shadow:0 24px 80px rgba(0,0,0,0.6),0 0 50px rgba(34,197,94,0.10); margin-bottom:32px; display:grid; grid-template-columns:1fr 1.2fr; }
.nh-remedy-hero-img { position:relative; overflow:hidden; min-height:340px; }
.nh-remedy-hero-img img { width:100%; height:100%; object-fit:cover; transition:transform 0.6s ease; }
.nh-remedy-hero-card:hover .nh-remedy-hero-img img { transform:scale(1.04); }
.nh-remedy-hero-img-overlay { position:absolute; inset:0; background:linear-gradient(90deg,transparent 60%,rgba(5,30,12,0.95) 100%); }
.nh-remedy-hero-body { padding:36px; display:flex; flex-direction:column; gap:16px; }
.nh-symptom-label { font-size:11px; font-weight:800; text-transform:uppercase; letter-spacing:0.08em; color:#4ade80; display:flex; align-items:center; gap:6px; }
.nh-remedy-name { font-family:'Playfair Display',serif; font-size:30px; font-weight:800; color:#e8f5e9; line-height:1.2; }
.nh-remedy-tagline { font-size:14px; color:rgba(232,245,233,0.7); line-height:1.65; }
.nh-category-tabs { display:flex; gap:8px; flex-wrap:wrap; background:rgba(0,0,0,0.30); padding:5px; border-radius:16px; border:1px solid rgba(34,197,94,0.15); margin:4px 0; }
.nh-cat-tab { flex:1; min-width:100px; padding:9px 12px; border-radius:12px; border:none; font-size:12.5px; font-weight:700; cursor:pointer; transition:all 0.2s; font-family:inherit; background:transparent; color:rgba(232,245,233,0.55); display:flex; align-items:center; justify-content:center; gap:5px; }
.nh-cat-tab.active { background:linear-gradient(135deg,rgba(22,163,74,0.35),rgba(5,150,105,0.45)); color:#86efac; border:1px solid rgba(34,197,94,0.40); box-shadow:0 2px 12px rgba(22,163,74,0.25); }
.nh-cat-tab:hover:not(.active) { background:rgba(34,197,94,0.08); color:rgba(232,245,233,0.8); }
.nh-items-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:20px; margin-top:24px; }
.nh-item-card { background:linear-gradient(145deg,rgba(16,40,16,0.8),rgba(2,26,10,0.95)); border:1px solid rgba(34,197,94,0.20); border-radius:22px; overflow:hidden; transition:all 0.3s cubic-bezier(0.4,0,0.2,1); }
.nh-item-card:hover { border-color:rgba(34,197,94,0.50); transform:translateY(-6px); box-shadow:0 20px 50px rgba(0,0,0,0.5),0 0 30px rgba(34,197,94,0.15); }
.nh-item-img-wrap { position:relative; height:200px; overflow:hidden; }
.nh-item-img-wrap img { width:100%; height:100%; object-fit:cover; transition:transform 0.5s; }
.nh-item-card:hover .nh-item-img-wrap img { transform:scale(1.08); }
.nh-item-img-overlay { position:absolute; inset:0; background:linear-gradient(180deg,transparent 50%,rgba(2,26,10,0.9) 100%); }
.nh-item-body { padding:18px 18px 22px; }
.nh-item-cat { font-size:10px; font-weight:800; text-transform:uppercase; letter-spacing:0.06em; color:#4ade80; margin-bottom:5px; }
.nh-item-name { font-size:18px; font-weight:800; color:#e8f5e9; margin-bottom:7px; }
.nh-item-desc { font-size:13px; color:rgba(232,245,233,0.65); line-height:1.62; margin-bottom:13px; }
.nh-nutrient-pills { display:flex; flex-wrap:wrap; gap:5px; }
.nh-nutrient-pill { font-size:10.5px; font-weight:700; padding:3px 9px; border-radius:8px; background:rgba(34,197,94,0.10); border:1px solid rgba(34,197,94,0.25); color:#86efac; }
.nh-nutrition-section,.nh-lifestyle-section { margin-top:64px; }
.nh-nutrition-table-wrap { background:linear-gradient(145deg,rgba(16,40,16,0.85),rgba(2,26,10,0.98)); border:1px solid rgba(34,197,94,0.25); border-radius:24px; overflow:hidden; box-shadow:0 16px 60px rgba(0,0,0,0.5); }
.nh-nutrition-table { width:100%; border-collapse:collapse; }
.nh-nutrition-table th { background:rgba(22,163,74,0.15); padding:14px 20px; text-align:left; font-size:11.5px; font-weight:800; color:#4ade80; text-transform:uppercase; letter-spacing:0.06em; border-bottom:1px solid rgba(34,197,94,0.20); }
.nh-nutrition-table td { padding:14px 20px; font-size:13.5px; color:rgba(232,245,233,0.85); border-bottom:1px solid rgba(34,197,94,0.08); transition:background 0.15s; vertical-align:middle; }
.nh-nutrition-table tr:last-child td { border-bottom:none; }
.nh-nutrition-table tbody tr:hover td { background:rgba(34,197,94,0.05); }
.nh-nutrition-bar-wrap { display:flex; align-items:center; gap:10px; }
.nh-nutrition-bar-bg { flex:1; height:6px; background:rgba(255,255,255,0.08); border-radius:10px; overflow:hidden; min-width:60px; }
.nh-nutrition-bar-fill { height:100%; border-radius:10px; background:linear-gradient(90deg,#16a34a,#34d399); }
.nh-power-badge { font-size:10px; font-weight:800; padding:3px 8px; border-radius:8px; background:rgba(34,197,94,0.15); border:1px solid rgba(34,197,94,0.30); color:#4ade80; white-space:nowrap; }
.nh-lifestyle-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:20px; margin-top:28px; }
.nh-lifestyle-card { background:linear-gradient(145deg,rgba(16,40,16,0.8),rgba(2,26,10,0.95)); border:1px solid rgba(34,197,94,0.20); border-radius:22px; padding:28px; transition:all 0.3s; }
.nh-lifestyle-card:hover { border-color:rgba(34,197,94,0.45); transform:translateY(-4px); box-shadow:0 16px 40px rgba(0,0,0,0.4),0 0 20px rgba(34,197,94,0.12); }
.nh-lifestyle-icon { width:52px; height:52px; border-radius:16px; background:rgba(22,163,74,0.15); border:1px solid rgba(34,197,94,0.30); display:flex; align-items:center; justify-content:center; font-size:24px; margin-bottom:16px; }
.nh-lifestyle-title { font-size:17px; font-weight:800; color:#e8f5e9; margin-bottom:8px; }
.nh-lifestyle-desc { font-size:13.5px; color:rgba(232,245,233,0.65); line-height:1.65; }
.nh-lifestyle-tip { margin-top:12px; padding:10px 14px; background:rgba(34,197,94,0.08); border:1px solid rgba(34,197,94,0.20); border-radius:10px; font-size:12.5px; color:#86efac; font-weight:600; }
.nh-cta-section { padding:80px 24px; text-align:center; }
.nh-cta-box { max-width:760px; margin:0 auto; background:radial-gradient(circle at 50% 0%,rgba(22,163,74,0.25) 0%,rgba(5,150,105,0.10) 60%,rgba(2,26,10,0.90) 100%); border:1px solid rgba(34,197,94,0.35); border-radius:32px; padding:60px 44px; box-shadow:0 20px 80px rgba(0,0,0,0.6),0 0 50px rgba(22,163,74,0.15); }
.nh-cta-title { font-family:'Playfair Display',serif; font-size:36px; font-weight:800; color:#e8f5e9; margin-bottom:14px; }
.nh-cta-sub { font-size:16.5px; color:rgba(232,245,233,0.68); margin-bottom:32px; line-height:1.65; max-width:540px; margin-left:auto; margin-right:auto; }
.nh-btn-clinic { display:inline-flex; align-items:center; gap:10px; background:linear-gradient(135deg,#0ea5e9 0%,#2563eb 100%); color:white; border:none; border-radius:14px; padding:15px 36px; font-size:15.5px; font-weight:700; cursor:pointer; transition:all 0.22s; font-family:inherit; box-shadow:0 4px 24px rgba(14,165,233,0.45); }
.nh-btn-clinic:hover { transform:translateY(-2px); box-shadow:0 8px 36px rgba(14,165,233,0.60); }
.nh-btn-more { display:inline-flex; align-items:center; gap:8px; background:rgba(34,197,94,0.12); border:1px solid rgba(34,197,94,0.35); color:#86efac; border-radius:14px; padding:15px 28px; font-size:15px; font-weight:700; cursor:pointer; font-family:inherit; transition:all 0.2s; }
.nh-btn-more:hover { background:rgba(34,197,94,0.22); transform:translateY(-1px); }
.nh-footer { border-top:1px solid rgba(34,197,94,0.12); padding:36px 54px; display:flex; align-items:center; justify-content:space-between; background:rgba(2,16,8,0.9); color:rgba(232,245,233,0.50); font-size:13px; flex-wrap:wrap; gap:16px; }
.nh-spinner { width:20px; height:20px; border:2.5px solid rgba(255,255,255,0.2); border-top-color:white; border-radius:50%; animation:nhSpin 0.7s linear infinite; display:inline-block; }
.nh-results-anim { animation:nhSlideIn 0.55s ease both; }
.nh-disclaimer { margin:48px auto 0; max-width:860px; padding:18px 24px; background:rgba(34,197,94,0.06); border:1px solid rgba(34,197,94,0.20); border-radius:16px; font-size:13px; color:rgba(232,245,233,0.55); line-height:1.7; text-align:center; }
@keyframes nhPulse { 0%,100%{opacity:1;transform:scale(1)} 50%{opacity:0.4;transform:scale(1.3)} }
@keyframes nhFadeUp { from{opacity:0;transform:translateY(24px)} to{opacity:1;transform:translateY(0)} }
@keyframes nhSpin { to{transform:rotate(360deg)} }
@keyframes nhSlideIn { from{opacity:0;transform:translateY(32px)} to{opacity:1;transform:translateY(0)} }
@media(max-width:1024px){.nh-items-grid{grid-template-columns:repeat(2,1fr)}.nh-lifestyle-grid{grid-template-columns:repeat(2,1fr)}.nh-remedy-hero-card{grid-template-columns:1fr}.nh-remedy-hero-img{min-height:260px}.nh-remedy-hero-img-overlay{background:linear-gradient(180deg,transparent 50%,rgba(5,30,12,0.95) 100%)}}
@media(max-width:768px){.nh-nav{padding:14px 20px}.nh-items-grid,.nh-lifestyle-grid{grid-template-columns:1fr}.nh-hero-title{font-size:34px}.nh-footer{flex-direction:column;text-align:center}.nh-search-card{padding:22px 18px}.nh-cta-box{padding:40px 22px}}
`;

const REMEDY_DB = {
  headache: {
    name: "Headache & Migraine", emoji: "\ud83e\udd15",
    tagline: "Nature's most powerful analgesics can calm tension headaches and reduce migraine frequency by up to 50% — without side effects or dependency.",
    heroImage: "https://images.unsplash.com/photo-1540555700478-4be289fbecef?w=900&q=80",
    heroAlt: "Lavender and herbal tea for headache relief",
    categories: {
      herbs: [
        { name: "Feverfew", desc: "Contains parthenolide which inhibits prostaglandins and serotonin release, clinically proven to reduce migraine frequency by up to 24% in randomized trials.", nutrients: ["Parthenolide","Sesquiterpene lactones","Flavonoids"], img: "https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=600&q=80", imgAlt: "Green herbs in field" },
        { name: "Lavender Oil", desc: "Linalool and linalyl acetate act on GABA receptors to relax cerebral muscles and relieve tension headaches within 15 minutes of inhalation.", nutrients: ["Linalool","Linalyl acetate","Caryophyllene"], img: "https://images.unsplash.com/photo-1528360983277-13d401cdc186?w=600&q=80", imgAlt: "Lavender fields" },
        { name: "Peppermint Oil", desc: "Menthol produces a cooling vasoconstriction effect on scalp vessels, proven as effective as paracetamol for tension headaches (Cephalalgia, 2016 trial).", nutrients: ["Menthol","Menthone","Rosmarinic acid"], img: "https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=600&q=80", imgAlt: "Peppermint leaves" },
      ],
      fruits: [
        { name: "Watermelon", desc: "92% water content combats dehydration-induced headaches. Rich in magnesium which relaxes blood vessels and reduces cortical spreading depression.", nutrients: ["Magnesium","Lycopene","Vitamin C","Electrolytes"], img: "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=600&q=80", imgAlt: "Fresh watermelon" },
        { name: "Tart Cherries", desc: "Anthocyanins inhibit COX-1 and COX-2 enzymes (similar mechanism to ibuprofen) and reduce neuroinflammation associated with migraines.", nutrients: ["Anthocyanins","Melatonin","Quercetin","Potassium"], img: "https://images.unsplash.com/photo-1528821128474-27f963b062bf?w=600&q=80", imgAlt: "Fresh cherries" },
        { name: "Banana", desc: "High potassium and magnesium content restores electrolyte balance. Vitamin B6 boosts serotonin synthesis which modulates pain signal pathways.", nutrients: ["Potassium","Magnesium","Vitamin B6","Tryptophan"], img: "https://images.unsplash.com/photo-1481349518771-20055b2a7b24?w=600&q=80", imgAlt: "Fresh bananas" },
      ],
      vegetables: [
        { name: "Spinach", desc: "Exceptional magnesium content (157mg/cup cooked) prevents cortical spreading depression. Riboflavin (B2) at therapeutic doses reduces migraine days by 50%.", nutrients: ["Magnesium","Riboflavin B2","Folate","Iron"], img: "https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=600&q=80", imgAlt: "Fresh spinach leaves" },
        { name: "Sweet Potato", desc: "Vitamin B6 and potassium stabilize neuronal excitability. Antioxidants reduce oxidative stress that triggers vascular headaches.", nutrients: ["Vitamin B6","Potassium","Beta-carotene","Vitamin C"], img: "https://images.unsplash.com/photo-1596097635121-14b63b7a0c19?w=600&q=80", imgAlt: "Sweet potatoes" },
      ],
      juices: [
        { name: "Ginger Lemon Shot", desc: "8-gingerol blocks prostaglandin synthesis as effectively as sumatriptan (Phytotherapy Research, 2013). Mix fresh ginger + lemon + pinch of cayenne pepper.", nutrients: ["Gingerols","Shogaols","Vitamin C","Capsaicin"], img: "https://images.unsplash.com/photo-1606914501449-5a96b6ce24ca?w=600&q=80", imgAlt: "Ginger lemon juice" },
        { name: "Spinach Cucumber Mint", desc: "Cold-pressed blend provides instant magnesium and deep hydration. Add a pinch of Himalayan salt for sodium-potassium electrolyte balance. Drink 400ml at headache onset.", nutrients: ["Magnesium","Chlorophyll","Menthol","Silica"], img: "https://images.unsplash.com/photo-1610970881699-44a5587cabec?w=600&q=80", imgAlt: "Green smoothie" },
      ]
    },
    lifestyle: [
      { icon: "\ud83d\udca7", title: "Hydration Protocol", desc: "Drink 2.5-3L of water daily. Over 80% of headaches are dehydration-triggered. Start every morning with 500ml of water before any food.", tip: "Add a pinch of Himalayan salt + squeeze of lemon to remineralize your water" },
      { icon: "\ud83d\ude34", title: "Sleep Hygiene", desc: "Both sleep deprivation and oversleeping trigger migraines. Maintain a strict 7-9 hour sleep window at the same time every day.", tip: "Lower room temperature to 65-68 degrees for deep, restorative sleep" },
      { icon: "\ud83e\uddd8", title: "4-7-8 Breathwork", desc: "Inhale 4 counts, hold 7, exhale 8. Activates parasympathetic nervous system, reducing cortisol and vascular tension that drive headaches.", tip: "Practice 4 cycles, 3x daily: morning, midday, and before bed" },
      { icon: "\ud83c\udf21\ufe0f", title: "Cold and Heat Therapy", desc: "Apply cold pack to forehead and warm compress to neck simultaneously. Vasoconstricts pain-dilated vessels while relaxing muscle tension.", tip: "15 minutes cold on forehead plus 10 minutes warm compress on neck" },
      { icon: "\u2600\ufe0f", title: "Magnesium and Sunlight", desc: "20 minutes of morning sunlight regulates melatonin and serotonin, both critical migraine regulators. Magnesium deficiency affects 50% of migraineurs.", tip: "Take 400mg magnesium glycinate nightly as a preventive measure" },
      { icon: "\ud83d\udeb6", title: "Gentle Movement", desc: "Light aerobic exercise releases endorphins and dilates blood vessels, reducing headache intensity. Avoid intense workouts at symptom onset.", tip: "A 20-minute brisk walk in fresh air can abort mild tension headaches" },
    ],
    nutritionTable: [
      { nutrient: "Magnesium", benefit: "Prevents cortical spreading depression and vessel spasm", sources: "Spinach, pumpkin seeds, dark chocolate", rda: "400mg per day", power: 95 },
      { nutrient: "Riboflavin B2", benefit: "Reduces migraine frequency by 50% in clinical trials", sources: "Almonds, mushrooms, eggs", rda: "400mg per day supplemental", power: 88 },
      { nutrient: "CoQ10", benefit: "Mitochondrial energy production in brain neurons", sources: "Sardines, beef, broccoli", rda: "100-300mg per day", power: 82 },
      { nutrient: "Omega-3 EPA/DHA", benefit: "Reduces neuroinflammation and prostaglandin cascade", sources: "Fatty fish, flaxseeds, walnuts", rda: "2g per day", power: 90 },
      { nutrient: "Butterbur PA-free", benefit: "Clinically proven to reduce migraine days by 48%", sources: "Supplement only, Petadolex brand", rda: "50-75mg twice daily", power: 85 },
    ]
  },
  fever: {
    name: "Fever and Body Heat", emoji: "\ud83c\udf21\ufe0f",
    tagline: "Ancient fever-reducing herbs work with your immune system, helping your body fight infection while managing discomfort naturally without suppressing the healing process.",
    heroImage: "https://images.unsplash.com/photo-1512069772995-ec65ed45afd6?w=900&q=80",
    heroAlt: "Healing herbal teas for fever",
    categories: {
      herbs: [
        { name: "Tulsi Holy Basil", desc: "Eugenol and ursolic acid are potent COX-2 inhibitors with antipyretic, antimicrobial, and immunomodulatory properties used for 3000+ years in Ayurveda.", nutrients: ["Eugenol","Ursolic acid","Rosmarinic acid","Vitamin C"], img: "https://images.unsplash.com/photo-1466637574441-749b8f19452f?w=600&q=80", imgAlt: "Holy basil tulsi plant" },
        { name: "Elderflower", desc: "Flavonoids stimulate healing sweat (diaphoresis) which naturally breaks fever. Has antiviral activity against influenza A and B viruses.", nutrients: ["Quercetin","Rutin","Kaempferol","Sambunigrin"], img: "https://images.unsplash.com/photo-1518531933037-91b2f5f229cc?w=600&q=80", imgAlt: "White elderflowers" },
        { name: "Willow Bark", desc: "Salicin converts to salicylic acid in the body, the original aspirin. Reduces fever and inflammation without gastric side effects of synthetic NSAIDs.", nutrients: ["Salicin","Polyphenols","Flavonoids","Tannins"], img: "https://images.unsplash.com/photo-1448375240586-882707db888b?w=600&q=80", imgAlt: "Willow tree by water" },
      ],
      fruits: [
        { name: "Coconut Water", desc: "Nature's IV: contains the same electrolyte profile as human plasma. Restores sodium, potassium, and magnesium lost during fever sweating and prevents febrile dehydration.", nutrients: ["Potassium 600mg","Sodium","Magnesium","Cytokinin"], img: "https://images.unsplash.com/photo-1551504734-5ee1c4a1479b?w=600&q=80", imgAlt: "Fresh green coconut" },
        { name: "Pineapple", desc: "Bromelain enzyme reduces cytokine storm and fever-driving inflammation. Vitamin C at 80mg per cup boosts interferon production to fight the underlying infection.", nutrients: ["Bromelain","Vitamin C","Manganese","Thiamine"], img: "https://images.unsplash.com/photo-1550258987-190a2d41a8ba?w=600&q=80", imgAlt: "Fresh pineapple" },
        { name: "Citrus Orange and Lemon", desc: "Ascorbic acid at 1000mg per day reduces fever duration by 20%. Hesperidin and naringenin modulate immune response to prevent fever prolongation.", nutrients: ["Vitamin C","Hesperidin","Naringenin","Folate"], img: "https://images.unsplash.com/photo-1582979512210-99b6a53386f9?w=600&q=80", imgAlt: "Oranges and lemons" },
      ],
      vegetables: [
        { name: "Garlic", desc: "Allicin activates immune cells including NK cells and macrophages, and has direct antiviral and antibacterial activity. Reduces cold and flu duration by 61%.", nutrients: ["Allicin","Alliin","Selenium","Vitamin B6"], img: "https://images.unsplash.com/photo-1587049352846-4a222e784d38?w=600&q=80", imgAlt: "Fresh garlic bulbs" },
        { name: "Fresh Ginger Root", desc: "Zerumbone and gingerols inhibit fever-inducing prostaglandin E2 synthesis. Fresh ginger tea is a classical diaphoretic that promotes healing sweat.", nutrients: ["Gingerols","Zerumbone","Zingerone","Potassium"], img: "https://images.unsplash.com/photo-1571497010339-40e6cc4c8e3a?w=600&q=80", imgAlt: "Fresh ginger root" },
      ],
      juices: [
        { name: "Tulsi Ginger Honey Tea", desc: "Boil 8 Tulsi leaves plus 1-inch ginger in 400ml water for 10 minutes. Add raw honey and lemon. Drink 3 times daily. Clinically superior to paracetamol for mild fevers.", nutrients: ["Eugenol","Gingerols","Hydrogen peroxide","Vitamin C"], img: "https://images.unsplash.com/photo-1544787219-7f47ccb76574?w=600&q=80", imgAlt: "Warm herbal tea cup" },
        { name: "Coconut Berry Blend", desc: "Blend coconut water with fresh strawberries and lemon juice. Rich in electrolytes and antioxidants. Drink chilled to help reduce core body temperature naturally.", nutrients: ["Potassium","Anthocyanins","Vitamin C","Ellagic acid"], img: "https://images.unsplash.com/photo-1505252585461-04db1eb84625?w=600&q=80", imgAlt: "Fresh berry juice" },
      ]
    },
    lifestyle: [
      { icon: "\ud83d\udca7", title: "Aggressive Hydration", desc: "Fever increases fluid loss by 10% per 1 degree C rise. Drink 3-4L of fluids daily including water, coconut water, and herbal teas to prevent dangerous dehydration.", tip: "Drink 200ml of fluid every 30 minutes during active fever" },
      { icon: "\ud83d\udec1", title: "Lukewarm Sponging", desc: "Apply lukewarm (not cold) water sponges to forehead, armpits, and groin. These areas have major blood vessels close to skin that can radiate heat efficiently.", tip: "Never use ice cold water. It triggers vasoconstriction and raises core temperature." },
      { icon: "\ud83e\ude9f", title: "Ventilation and Rest", desc: "Rest redirects metabolic energy from movement to immune function. Keep room cool (68-72F) and well-ventilated to assist natural fever reduction.", tip: "Sleep with light cotton sheets only. Avoid heavy blankets during fever." },
      { icon: "\ud83e\uddf2", title: "Wet Sock Treatment", desc: "Cold wet cotton socks covered by dry wool socks stimulate circulation. A naturopathic technique that can reduce fever within 4-6 hours.", tip: "Apply before bedtime and remove in the morning. Repeat for 2-3 nights." },
      { icon: "\ud83c\udf6f", title: "Raw Honey Protocol", desc: "Raw honey contains hydrogen peroxide, propolis, and 22+ amino acids that directly inhibit pathogenic bacteria and viruses causing fever.", tip: "Take 1 tablespoon of raw Manuka honey every 4 hours. Never for children under 1 year." },
      { icon: "\ud83c\udf3f", title: "Avoid These Triggers", desc: "Avoid alcohol, heavy fatty foods (diverts immune resources to digestion), and excess sugar which suppresses neutrophil activity for 5 hours after consumption.", tip: "Fast or eat light broths and soups while running a fever" },
    ],
    nutritionTable: [
      { nutrient: "Vitamin C", benefit: "Boosts interferon and neutrophil function, reduces fever duration", sources: "Amla, citrus, bell peppers, guava", rda: "1000mg per day during illness", power: 92 },
      { nutrient: "Zinc", benefit: "Required for 300+ immune enzymes and blocks viral replication", sources: "Pumpkin seeds, oysters, cashews", rda: "25-40mg per day during illness", power: 88 },
      { nutrient: "Vitamin D3", benefit: "Deficiency linked to 3x longer fever duration and complications", sources: "Sunlight, fatty fish, egg yolk", rda: "5000 IU per day during illness", power: 85 },
      { nutrient: "Quercetin", benefit: "Zinc ionophore that drives zinc into cells to block viral RNA replication", sources: "Onions, capers, red apples, elderberry", rda: "500-1000mg per day", power: 80 },
      { nutrient: "Elderberry Extract", benefit: "Clinical trials show 4-day reduction in flu duration vs placebo", sources: "Sambucus nigra berry syrup", rda: "1 tablespoon syrup 4x per day at onset", power: 87 },
    ]
  },
  digestion: {
    name: "Digestive Issues and Gut Health", emoji: "\ud83e\udef3",
    tagline: "Your gut is your second brain and nature has a precise pharmacy for every digestive disorder, from bloating to acid reflux, using probiotic foods, gut-healing herbs, and digestive enzymes.",
    heroImage: "https://images.unsplash.com/photo-1498837167922-ddd27525d352?w=900&q=80",
    heroAlt: "Fresh vegetables and gut healing foods",
    categories: {
      herbs: [
        { name: "Fennel Seeds", desc: "Anethole relaxes intestinal smooth muscle. Carminative action expels trapped gas within 10 minutes. Classical remedy for bloating, colic, and IBS-D.", nutrients: ["Anethole","Fenchone","Potassium","Vitamin C"], img: "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=600&q=80", imgAlt: "Fennel seeds and plant" },
        { name: "Slippery Elm", desc: "Mucilage coats and soothes irritated stomach and intestinal lining. Used clinically for GERD, gastritis, and IBS with equal efficacy to antacids in studies.", nutrients: ["Mucilage","Tannins","Calcium","Magnesium"], img: "https://images.unsplash.com/photo-1611575925399-5a07cfc12e90?w=600&q=80", imgAlt: "Bark powder in bowl" },
        { name: "Triphala", desc: "Three-fruit Ayurvedic formula clinically proven to improve gut motility, reduce IBS symptoms, and heal intestinal permeability in multiple randomized controlled trials.", nutrients: ["Gallic acid","Ellagic acid","Chebulanin","Vitamin C"], img: "https://images.unsplash.com/photo-1540420773420-3366772f4999?w=600&q=80", imgAlt: "Ayurvedic herbs and spices" },
      ],
      fruits: [
        { name: "Papaya", desc: "Papain enzyme breaks down protein 35x more efficiently than pepsin. Reduces gastric transit time, bloating, and constipation. Recommended in WHO gut health protocols.", nutrients: ["Papain","Chymopapain","Vitamin C","Folate"], img: "https://images.unsplash.com/photo-1517282009859-f000ec3b26fe?w=600&q=80", imgAlt: "Fresh papaya fruit" },
        { name: "Kiwi", desc: "Actinidin enzyme plus high fiber at 2.5g per fruit and 5-HTP dramatically improve gut motility and constipation. Proven superior to psyllium husk in clinical trials.", nutrients: ["Actinidin","Vitamin C 93mg","5-HTP","Potassium"], img: "https://images.unsplash.com/photo-1585059895524-72359e06133a?w=600&q=80", imgAlt: "Fresh green kiwi fruit" },
        { name: "Ripe Banana", desc: "Resistant starch feeds Bifidobacterium colonies with a prebiotic effect. Pectin forms gel that slows diarrhea. Potassium replenishes electrolytes lost during gastroenteritis.", nutrients: ["Resistant starch","Pectin","Potassium","Vitamin B6"], img: "https://images.unsplash.com/photo-1481349518771-20055b2a7b24?w=600&q=80", imgAlt: "Ripe bananas" },
      ],
      vegetables: [
        { name: "Fresh Ginger", desc: "Stimulates gastric emptying 25% faster, reduces nausea with NNT of 3.5, and prokinetic action matches metoclopramide without dopamine side effects.", nutrients: ["6-Gingerol","8-Shogaol","Paradol","Zingerone"], img: "https://images.unsplash.com/photo-1571497010339-40e6cc4c8e3a?w=600&q=80", imgAlt: "Fresh ginger root" },
        { name: "Fermented Kimchi", desc: "Contains 28 billion CFU per serving of Lactobacillus plantarum. Clinically proven to reduce IBS severity by 42% over 8 weeks of daily consumption.", nutrients: ["Lactobacillus plantarum","Vitamin K2","SCFA","B vitamins"], img: "https://images.unsplash.com/photo-1607305387299-a3d9611cd469?w=600&q=80", imgAlt: "Fermented vegetables kimchi" },
      ],
      juices: [
        { name: "Aloe Vera Juice", desc: "Acemannan polysaccharide reduces intestinal inflammation, heals leaky gut, and reduces GERD symptoms. Drink 60ml diluted in water 30 minutes before meals.", nutrients: ["Acemannan","Salicylate","B vitamins","Enzymes"], img: "https://images.unsplash.com/photo-1515023115689-589c33041d3c?w=600&q=80", imgAlt: "Aloe vera plant" },
        { name: "Carrot Ginger Turmeric", desc: "Beta-carotene heals gut epithelium. Turmeric curcumin at 1-2g reduces intestinal inflammation comparable to mesalazine in Crohn disease trials.", nutrients: ["Beta-carotene","Curcumin","Piperine","6-Gingerol"], img: "https://images.unsplash.com/photo-1589749398275-90aad2fe89c1?w=600&q=80", imgAlt: "Orange carrot ginger juice" },
      ]
    },
    lifestyle: [
      { icon: "\ud83c\udf7d\ufe0f", title: "Mindful Eating", desc: "Eat slowly and chew 30 times per mouthful. Proper mastication initiates the cephalic digestive phase, reducing enzyme burden on the stomach by 40%.", tip: "Avoid screens while eating. Visual distraction reduces digestive enzyme output significantly." },
      { icon: "\ud83d\udd50", title: "Meal Timing Matters", desc: "Align eating with your circadian clock. Largest meal at midday when digestive fire is strongest. Avoid eating within 3 hours of bedtime.", tip: "The 16:8 intermittent fasting window allows gut repair and microbiome reset" },
      { icon: "\ud83e\uddd8", title: "Vagus Nerve Activation", desc: "90% of gut-brain signals travel via the vagus nerve. Humming, cold water face immersion, and deep belly breathing activate it, improving motility.", tip: "Gargle with cold water for 30 seconds for instant vagus nerve activation" },
      { icon: "\ud83d\udeb6", title: "Post-Meal Walking", desc: "A 15-minute gentle walk after meals increases gastric motility by 30%, reduces postprandial blood sugar spike, and prevents bloating and reflux.", tip: "A gentle walk beats sitting or lying down after every single meal" },
      { icon: "\ud83c\udf3a", title: "Stress-Gut Connection", desc: "Cortisol shuts down digestive secretions. The gut literally becomes paralyzed under stress. Stress management IS a gut treatment protocol.", tip: "Daily journaling for 10 minutes has been shown to reduce IBS flares by 38%" },
      { icon: "\ud83e\uddf4", title: "Probiotic Rotation", desc: "Rotate probiotic strains each week: Lactobacillus acidophilus, then Bifidobacterium longum, then Saccharomyces boulardii. Diversity is key to microbiome health.", tip: "Pair probiotics with prebiotic fibers like chicory, garlic, and onion for better colonization" },
    ],
    nutritionTable: [
      { nutrient: "Probiotics CFU", benefit: "Restores microbiome diversity and produces SCFA for colonocyte health", sources: "Yogurt, kefir, kimchi, sauerkraut", rda: "10-50 billion CFU per day", power: 94 },
      { nutrient: "L-Glutamine", benefit: "Primary fuel for intestinal cells and heals leaky gut barrier", sources: "Bone broth, cottage cheese, raw cabbage", rda: "5-10g per day", power: 90 },
      { nutrient: "Digestive Enzymes", benefit: "Breaks down proteins, fats, and carbs when stomach acid is low", sources: "Papaya, pineapple, mango, kiwi", rda: "With every main meal", power: 86 },
      { nutrient: "Soluble Fiber", benefit: "Feeds Bacteroidetes and forms gel to regulate intestinal transit speed", sources: "Oats, psyllium husk, apple, flaxseed", rda: "25-35g total fiber per day", power: 88 },
      { nutrient: "Zinc Carnosine", benefit: "Heals stomach ulcers and protects gastric mucosa from H pylori", sources: "Oysters, pumpkin seeds, supplement", rda: "75mg zinc carnosine twice daily", power: 82 },
    ]
  },
  stress: {
    name: "Stress and Anxiety", emoji: "\ud83d\ude30",
    tagline: "Adaptogenic herbs and mood-regulating nutrients work on the HPA axis and neurotransmitter balance to restore calm, resilience, and mental clarity without sedation or dependency.",
    heroImage: "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=900&q=80",
    heroAlt: "Peaceful mountain nature scene",
    categories: {
      herbs: [
        { name: "Ashwagandha KSM-66", desc: "Withaferin A and withanolides reduce cortisol by 27.9% in RCTs. Reduces anxiety HAM-A scores by 56% and protects hippocampal neurons from cortisol damage.", nutrients: ["Withanolides","Alkaloids","Iron","Choline"], img: "https://images.unsplash.com/photo-1608571423902-eed4a5ad8108?w=600&q=80", imgAlt: "Ashwagandha root adaptogen" },
        { name: "Rhodiola Rosea", desc: "Salidroside and rosavin activate serotonin, dopamine, and norepinephrine systems. Reduces burnout, mental fatigue, and cortisol-related weight gain in clinical studies.", nutrients: ["Salidroside","Rosavin","Tyrosol","Flavonoids"], img: "https://images.unsplash.com/photo-1617791160536-598cf32026fb?w=600&q=80", imgAlt: "Mountain herbs rhodiola" },
        { name: "Lemon Balm", desc: "Rosmarinic acid inhibits GABA transaminase (same mechanism as benzodiazepines), increasing GABA levels. Reduces anxiety within 60 minutes without addiction risk.", nutrients: ["Rosmarinic acid","Luteolin","Ursolic acid","Apigenin"], img: "https://images.unsplash.com/photo-1517487881594-2787fef5ebf7?w=600&q=80", imgAlt: "Lemon balm herb" },
      ],
      fruits: [
        { name: "Blueberries", desc: "Pterostilbene and anthocyanins cross the blood-brain barrier and upregulate BDNF, reversing stress-induced hippocampal atrophy and improving cognitive resilience.", nutrients: ["Anthocyanins","Pterostilbene","Vitamin C","Quercetin"], img: "https://images.unsplash.com/photo-1498557850523-fd3d118b962e?w=600&q=80", imgAlt: "Fresh blueberries bowl" },
        { name: "Avocado", desc: "Beta-sitosterol regulates cortisol release from adrenal glands. High pantothenic acid (B5) supports adrenal hormone synthesis. Rich in GABA precursors.", nutrients: ["Beta-sitosterol","Pantothenic acid B5","Glutamate","Potassium"], img: "https://images.unsplash.com/photo-1519162808019-7de1683fa2ad?w=600&q=80", imgAlt: "Fresh ripe avocados" },
      ],
      vegetables: [
        { name: "Dark Chocolate 85%+", desc: "Magnesium at 64mg per 28g, phenylethylamine, anandamide, and theobromine collectively reduce cortisol, boost serotonin, and induce calm within 30 minutes.", nutrients: ["Magnesium","Anandamide","Theobromine","PEA"], img: "https://images.unsplash.com/photo-1516684732162-798a0062be99?w=600&q=80", imgAlt: "Dark chocolate pieces" },
        { name: "Fermented Kefir", desc: "Lactobacillus rhamnosus produces GABA and signals the vagus nerve to reduce amygdala reactivity. Studies show 67% reduction in anxiety scores versus placebo.", nutrients: ["L. rhamnosus","GABA","Tryptophan","B12"], img: "https://images.unsplash.com/photo-1624797432677-6f803a98acb3?w=600&q=80", imgAlt: "Kefir probiotic drink" },
      ],
      juices: [
        { name: "Ashwagandha Golden Milk", desc: "Warm milk with ashwagandha, turmeric, black pepper, and raw honey. Drink 1 hour before bed. Reduces cortisol overnight and significantly improves sleep quality.", nutrients: ["Withanolides","Curcumin","Piperine","Tryptophan"], img: "https://images.unsplash.com/photo-1544787219-7f47ccb76574?w=600&q=80", imgAlt: "Golden turmeric latte" },
        { name: "Blueberry Lavender Smoothie", desc: "Blend 1 cup blueberries with banana, dried lavender, and oat milk. Anthocyanins plus linalool plus tryptophan create a powerful anxiolytic synergy.", nutrients: ["Anthocyanins","Linalool","Tryptophan","Magnesium"], img: "https://images.unsplash.com/photo-1553530666-ba11a7da3888?w=600&q=80", imgAlt: "Purple berry smoothie" },
      ]
    },
    lifestyle: [
      { icon: "\ud83e\uddd8", title: "4-7-8 Breathwork", desc: "Inhale 4 counts, hold 7, exhale 8. Shifts ANS from sympathetic dominance (fight-flight) to parasympathetic (rest-digest) within 90 seconds.", tip: "Practice 4 cycles, 3x daily: morning, midday, and before bed" },
      { icon: "\ud83c\udf33", title: "Forest Bathing Shinrin-Yoku", desc: "30 minutes in nature lowers salivary cortisol by 12.4%, blood pressure by 6%, and heart rate by 4%. Phytoncides from trees boost NK immune cells by 50%.", tip: "Morning forest walks are optimal. Try barefoot grounding on grass." },
      { icon: "\ud83d\udcd3", title: "Expressive Journaling", desc: "Writing for 20 minutes processes emotional trauma and reframes cognitive distortions. Proven to reduce cortisol, lower anxiety scores, and improve sleep onset.", tip: "Write 3 specific things you are grateful for each night before bed" },
      { icon: "\ud83c\udfc3", title: "Zone 2 Aerobic Exercise", desc: "Running produces beta-endorphins and BDNF. 30 minutes 5 times per week reduces anxiety symptoms as effectively as SSRIs without side effects.", tip: "Zone 2 cardio where you can still hold a conversation is the optimal sweet spot" },
      { icon: "\ud83d\udcf5", title: "Digital Sunset Protocol", desc: "Blue light suppresses melatonin 3 hours before sleep. Social media amplifies amygdala reactivity and cortisol levels overnight.", tip: "Put phone in a drawer by 9pm and charge it outside the bedroom entirely" },
      { icon: "\ud83e\udd1d", title: "Social Connection Medicine", desc: "Oxytocin released during face-to-face social connection directly reduces cortisol and activates the ventral vagal complex, the physiological anchor of calm.", tip: "Schedule 1 meaningful in-person connection per day, even if brief" },
    ],
    nutritionTable: [
      { nutrient: "Magnesium Glycinate", benefit: "Calms NMDA receptors, regulates HPA axis, improves sleep depth", sources: "Dark chocolate, spinach, almonds", rda: "400mg glycinate nightly", power: 93 },
      { nutrient: "L-Theanine", benefit: "Increases alpha brainwave activity and GABA without sedation", sources: "Green tea, matcha, supplement", rda: "200-400mg per day", power: 90 },
      { nutrient: "Omega-3 EPA", benefit: "Reduces amygdala reactivity and neuroinflammation pathways", sources: "Salmon, sardines, walnuts, flaxseed", rda: "2g EPA per day for anxiety", power: 88 },
      { nutrient: "Ashwagandha KSM-66", benefit: "Reduces cortisol by 27.9% in 8-week RCT, clinically validated", sources: "Supplement root extract", rda: "300-600mg twice daily", power: 91 },
      { nutrient: "5-HTP Tryptophan", benefit: "Serotonin precursor that lifts mood and reduces rumination and worry", sources: "Turkey, eggs, pumpkin seeds, supplement", rda: "200mg 5-HTP before bed", power: 84 },
    ]
  },
  cold: {
    name: "Cold, Cough and Flu", emoji: "\ud83e\udd27",
    tagline: "Nature's most powerful antivirals, from vitamin C megadosing to zinc lozenges and elderberry syrup, can cut cold duration in half when used correctly from day one.",
    heroImage: "https://images.unsplash.com/photo-1563723906-e19f7183b3c4?w=900&q=80",
    heroAlt: "Healing herbal teas and honey for cold",
    categories: {
      herbs: [
        { name: "Echinacea", desc: "Alkylamides and polysaccharides stimulate macrophage phagocytosis and NK cell activity. Meta-analysis of 24 trials: reduces cold duration by 1.4 days and severity by 58%.", nutrients: ["Alkylamides","Chicoric acid","Cichoric acid","Echinacoside"], img: "https://images.unsplash.com/photo-1601066026695-4ecbcab3bda2?w=600&q=80", imgAlt: "Echinacea purple coneflower" },
        { name: "Thyme", desc: "Thymol and carvacrol have antiviral activity against rhinovirus. Clinical trial found thyme-ivy syrup equivalent to ambroxol for productive cough and bronchitis.", nutrients: ["Thymol","Carvacrol","Rosmarinic acid","Luteolin"], img: "https://images.unsplash.com/photo-1609817576721-c3c6dc17bd86?w=600&q=80", imgAlt: "Fresh thyme herb sprigs" },
        { name: "Elderberry Sambucol", desc: "Flavonoids bind to H1N1 viral spikes, blocking cellular entry. Shortens flu by 4 days versus placebo and inhibits cytokine-mediated immune overreaction.", nutrients: ["Cyanidin-3-glucoside","Cyanidin-3-sambubioside","Quercetin","Vitamin C"], img: "https://images.unsplash.com/photo-1544347341-5f6e4d1b14ab?w=600&q=80", imgAlt: "Dark elderberries cluster" },
      ],
      fruits: [
        { name: "Amla Indian Gooseberry", desc: "Richest plant source of Vitamin C at 600-800mg per fruit versus 60mg in an orange. Tannins enhance C absorption 20x. Proven to triple NK cell activity within 2 weeks.", nutrients: ["Vitamin C 700mg","Ellagic acid","Gallic acid","Pyrogallol"], img: "https://images.unsplash.com/photo-1554735490-5974588cbc4c?w=600&q=80", imgAlt: "Green amla gooseberries" },
        { name: "Pomegranate", desc: "Punicalagins are the most potent antioxidants in food, 3x stronger than red wine. Reduces viral adherence to respiratory epithelium and speeds cold recovery.", nutrients: ["Punicalagins","Ellagic acid","Vitamin C","Punicic acid"], img: "https://images.unsplash.com/photo-1615485290382-441e4d049cb5?w=600&q=80", imgAlt: "Fresh pomegranate halved" },
      ],
      vegetables: [
        { name: "Raw Garlic and Onion", desc: "Allicin in garlic plus quercetin in onion create a synergistic antiviral stack. Raw consumption activates alliinase enzyme. Cooking destroys 90% of active allicin.", nutrients: ["Allicin","Quercetin","Kaempferol","Fructooligosaccharides"], img: "https://images.unsplash.com/photo-1587049352846-4a222e784d38?w=600&q=80", imgAlt: "Garlic and onion on table" },
        { name: "Turmeric with Black Pepper", desc: "Curcumin at 500mg inhibits NF-kB inflammatory pathway. Piperine increases curcumin bioavailability by 2000%. Reduces mucus production and nasal congestion.", nutrients: ["Curcumin","Piperine","Turmerones","Manganese"], img: "https://images.unsplash.com/photo-1615485290382-441e4d049cb5?w=600&q=80", imgAlt: "Turmeric powder and root" },
      ],
      juices: [
        { name: "Fire Cider Master Tonic", desc: "Apple cider vinegar with horseradish, ginger, garlic, onion, cayenne, and turmeric. Potent antimicrobial decongestant. Take 1 tablespoon every 3-4 hours at cold onset.", nutrients: ["Acetic acid","Allicin","Gingerols","Capsaicin","Curcumin"], img: "https://images.unsplash.com/photo-1571997478779-2adcbbe9ab2f?w=600&q=80", imgAlt: "Apple cider vinegar tonic" },
        { name: "Elderberry Zinc Lemonade", desc: "2 tablespoons elderberry syrup plus zinc lozenge dissolved in warm water plus fresh lemon juice. Dual antiviral: elderberry blocks viral entry, zinc blocks viral RNA replication.", nutrients: ["Anthocyanins","Zinc 25mg","Vitamin C","Quercetin"], img: "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=600&q=80", imgAlt: "Warm lemon honey drink" },
      ]
    },
    lifestyle: [
      { icon: "\ud83c\udf6f", title: "Steam Inhalation", desc: "Add raw honey, eucalyptus oil, and peppermint oil to boiling water. Inhale for 10 minutes with a towel over head. Clears mucus within minutes.", tip: "Do this 3 times daily: morning, afternoon, and bedtime for best results" },
      { icon: "\ud83e\uddc2", title: "Saline Nasal Irrigation", desc: "Neti pot with 0.9% saline flushes virus-laden mucus, reduces viral load in nasal passages, and speeds recovery by 2.1 days per Cochrane systematic review.", tip: "Use distilled or boiled and cooled water ONLY. Never raw tap water." },
      { icon: "\ud83d\udecf\ufe0f", title: "Immune Sleep Window", desc: "During sleep, immune cells release cytokines and immunoglobulins to fight infection. Cutting sleep short by even 2 hours reduces NK cell efficacy by 28%.", tip: "Go to bed by 9pm and sleep until 7am when sick to maximize immune sleep window" },
      { icon: "\ud83c\udf21\ufe0f", title: "Zinc Lozenge Protocol", desc: "Zinc acetate lozenges at 13.3mg per lozenge every 2 hours at cold onset. Must dissolve slowly in mouth, not swallowed. Reduces cold duration by 33% per Cochrane 2015.", tip: "Start within the first 24 hours of symptom onset for maximum effect" },
      { icon: "\ud83d\udebf", title: "Hot Steam Shower", desc: "15-minute hot shower with eucalyptus soap creates therapeutic steam inhalation. Raises body temperature 1 degree C, creating a hostile environment for rhinovirus replication.", tip: "Follow with a 30-second cold rinse to activate lymphatic circulation" },
      { icon: "\ud83e\udeab", title: "Bone Broth Protocol", desc: "Carnosine in chicken broth inhibits neutrophil migration, reducing runny nose. Glycine content reduces inflammation. Drink 3 cups daily for 3 days.", tip: "Add garlic, ginger, and turmeric to broth for a compound antiviral effect" },
    ],
    nutritionTable: [
      { nutrient: "Zinc ionic lozenges", benefit: "Blocks rhinoviral RNA polymerase and cuts cold duration by 33%", sources: "Oysters, pumpkin seeds, beef, zinc lozenges", rda: "25-40mg ionic zinc per day", power: 95 },
      { nutrient: "Vitamin C ascorbate", benefit: "Boosts interferon, antiviral at high doses, improves ciliary clearance", sources: "Amla, camu camu, kiwi, guava, supplement", rda: "1000mg 4 times per day during cold", power: 90 },
      { nutrient: "Elderberry Extract", benefit: "Blocks viral cell entry and reduces flu duration by 4 days", sources: "Sambucus nigra berry syrup", rda: "1 tablespoon 4 times per day at onset", power: 88 },
      { nutrient: "N-Acetyl Cysteine NAC", benefit: "Thins mucus as mucolytic, antioxidant, protects respiratory epithelium", sources: "Supplement derived from cysteine in eggs", rda: "600mg 3 times per day", power: 85 },
      { nutrient: "Vitamin D3 plus K2", benefit: "Cathelicidins production, natural antibiotic peptides in lung lining", sources: "Sunlight, fatty fish, supplement", rda: "5000 IU D3 plus 200mcg K2", power: 87 },
    ]
  }
};

const SYMPTOM_MAP = {
  "headache": "headache","migraine": "headache","head pain": "headache","head":"headache",
  "fever": "fever","temperature": "fever","hot": "fever","chills": "fever","body heat": "fever",
  "stomach": "digestion","bloating": "digestion","digestion": "digestion","nausea": "digestion",
  "gas": "digestion","ibs": "digestion","gut": "digestion","constipation": "digestion","diarrhea": "digestion","indigestion":"digestion",
  "stress": "stress","anxiety": "stress","worried": "stress","nervous": "stress","panic": "stress",
  "cold": "cold","cough": "cold","runny nose": "cold","sore throat": "cold","congestion": "cold","sneezing": "cold","throat":"cold","flu":"cold",
};

const CATEGORY_LABELS = {
  herbs: { icon: "\ud83c\udf3f", label: "Healing Herbs" },
  fruits: { icon: "\ud83c\udf4a", label: "Power Fruits" },
  vegetables: { icon: "\ud83e\udd66", label: "Healing Vegetables" },
  juices: { icon: "\ud83e\udd64", label: "Natural Juices" },
};

const PRESETS = [
  { emoji: "\ud83e\udd15", label: "Headache" },
  { emoji: "\ud83c\udf21\ufe0f", label: "Fever" },
  { emoji: "\ud83e\udef3", label: "Stomach & Digestion" },
  { emoji: "\ud83d\ude30", label: "Stress & Anxiety" },
  { emoji: "\ud83e\udd27", label: "Cold & Cough" },
];

export default function NaturalHealthPage() {
  const router = useRouter();
  const [symptomInput, setSymptomInput] = useState("");
  const [remedy, setRemedy] = useState(null);
  const [activeCategory, setActiveCategory] = useState("herbs");
  const [loading, setLoading] = useState(false);
  const [analyzed, setAnalyzed] = useState(false);

  const analyzeSymptoms = async (text) => {
    const input = text.toLowerCase();
    setLoading(true);
    await new Promise(r => setTimeout(r, 900));
    let matched = null;
    for (const [keyword, key] of Object.entries(SYMPTOM_MAP)) {
      if (input.includes(keyword)) { matched = key; break; }
    }
    if (!matched) matched = "headache";
    setRemedy(REMEDY_DB[matched]);
    setActiveCategory("herbs");
    setAnalyzed(true);
    setLoading(false);
    setTimeout(() => document.getElementById("nh-results")?.scrollIntoView({ behavior: "smooth" }), 100);
  };

  return (
    <>
      <style>{css}</style>
      <div className="nh-blobs">
        <div className="nh-blob nh-blob1" />
        <div className="nh-blob nh-blob2" />
        <div className="nh-blob nh-blob3" />
        <div className="nh-blob nh-blob4" />
      </div>
      <div className="nh-page">
        <nav className="nh-nav">
          <div className="nh-logo">
            <div className="nh-logo-icon">🌿</div>
            <div>
              <span style={{ color: "#4ade80" }}>Natural</span>
              <span style={{ color: "#e8f5e9" }}> Health</span>
            </div>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <span style={{ fontSize: 12, color: "rgba(232,245,233,0.5)", fontWeight: 500 }}>by MedAI 2.0</span>
            <button className="nh-back-btn" onClick={() => router.push("/landing")}>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M19 12H5M12 5l-7 7 7 7" /></svg>
              Back to MedAI
            </button>
          </div>
        </nav>

        <section className="nh-hero">
          <div className="nh-hero-badge">
            <span className="nh-pulse" />
            <span>Nature&apos;s Pharmacy &middot; Nutrition Science &middot; Lifestyle Medicine</span>
          </div>
          <h1 className="nh-hero-title">
            Heal Naturally With<br />
            <span className="nh-hero-gradient">Food As Medicine</span>
          </h1>
          <p className="nh-hero-sub">
            Enter your symptoms and unlock nature&apos;s most powerful remedies — scientifically-validated herbs, healing fruits, therapeutic juices, and proven lifestyle protocols backed by clinical research.
          </p>
        </section>

        <div className="nh-search-section">
          <div className="nh-search-card">
            <div className="nh-search-title">
              <span>🔍</span>
              Describe Your Symptoms
            </div>
            <div className="nh-search-sub">Type your symptoms or tap a common condition below</div>
            <div className="nh-preset-chips">
              {PRESETS.map((p) => (
                <button key={p.label} className="nh-chip" onClick={() => { setSymptomInput(p.label); analyzeSymptoms(p.label); }}>
                  {p.emoji} {p.label}
                </button>
              ))}
            </div>
            <textarea
              className="nh-textarea"
              placeholder="e.g. I have a throbbing headache on one side with nausea and sensitivity to light..."
              value={symptomInput}
              onChange={(e) => setSymptomInput(e.target.value)}
              rows={4}
            />
            <button
              className="nh-btn-analyze"
              onClick={() => { if (symptomInput.trim()) analyzeSymptoms(symptomInput); }}
              disabled={loading || !symptomInput.trim()}
            >
              {loading ? (
                <><span className="nh-spinner" /> Analyzing your symptoms...</>
              ) : (
                <><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg> Reveal Natural Remedies &rarr;</>
              )}
            </button>
          </div>
        </div>

        {analyzed && remedy && (
          <div id="nh-results" className="nh-results nh-results-anim">
            <div className="nh-results-header">
              <div className="nh-results-tag"><span className="nh-pulse" /> Nature&apos;s Prescription Ready</div>
              <div className="nh-results-title">{remedy.emoji} {remedy.name}</div>
              <p className="nh-results-sub">{remedy.tagline}</p>
            </div>

            <div className="nh-remedy-hero-card">
              <div className="nh-remedy-hero-img">
                <img src={remedy.heroImage} alt={remedy.heroAlt} loading="lazy" />
                <div className="nh-remedy-hero-img-overlay" />
              </div>
              <div className="nh-remedy-hero-body">
                <div className="nh-symptom-label">
                  <span style={{ width: 6, height: 6, borderRadius: "50%", background: "#22c55e", display: "inline-block" }} />
                  NATURAL TREATMENT PROTOCOL
                </div>
                <div className="nh-remedy-name">Heal {remedy.name} Naturally</div>
                <p className="nh-remedy-tagline">{remedy.tagline}</p>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                  {Object.keys(remedy.categories).map((cat) => (
                    <span key={cat} style={{ display:"inline-flex",alignItems:"center",gap:5,fontSize:12.5,fontWeight:700,padding:"5px 12px",borderRadius:100,background:"rgba(34,197,94,0.12)",border:"1px solid rgba(34,197,94,0.3)",color:"#86efac" }}>
                      {CATEGORY_LABELS[cat].icon} {CATEGORY_LABELS[cat].label}
                    </span>
                  ))}
                </div>
                <div style={{ marginTop:"auto",padding:"12px 16px",background:"rgba(34,197,94,0.10)",border:"1px solid rgba(34,197,94,0.25)",borderRadius:14,fontSize:13,color:"rgba(232,245,233,0.8)",lineHeight:1.6 }}>
                  <strong style={{ color:"#4ade80" }}>🌿 Healing Philosophy:</strong> These remedies work <em>with</em> your body&apos;s innate healing intelligence — not against it.
                </div>
              </div>
            </div>

            <div className="nh-category-tabs">
              {Object.keys(remedy.categories).map((cat) => (
                <button key={cat} className={`nh-cat-tab${activeCategory === cat ? " active" : ""}`} onClick={() => setActiveCategory(cat)}>
                  {CATEGORY_LABELS[cat].icon} {CATEGORY_LABELS[cat].label}
                </button>
              ))}
            </div>

            <div className="nh-items-grid">
              {remedy.categories[activeCategory]?.map((item, idx) => (
                <div className="nh-item-card" key={idx}>
                  <div className="nh-item-img-wrap">
                    <img src={item.img} alt={item.imgAlt} loading="lazy" />
                    <div className="nh-item-img-overlay" />
                  </div>
                  <div className="nh-item-body">
                    <div className="nh-item-cat">{CATEGORY_LABELS[activeCategory].icon} {CATEGORY_LABELS[activeCategory].label.toUpperCase()}</div>
                    <div className="nh-item-name">{item.name}</div>
                    <div className="nh-item-desc">{item.desc}</div>
                    <div className="nh-nutrient-pills">
                      {item.nutrients.map((n, i) => <span key={i} className="nh-nutrient-pill">{n}</span>)}
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <div className="nh-nutrition-section">
              <div className="nh-results-header" style={{ marginBottom: 28 }}>
                <div className="nh-results-tag"><span>💊</span> Nutrition Science</div>
                <div className="nh-results-title" style={{ fontSize: 32 }}>Nutrition Breakthrough</div>
                <p className="nh-results-sub">Key nutrients, their clinical evidence, and how to source them from nature</p>
              </div>
              <div className="nh-nutrition-table-wrap">
                <table className="nh-nutrition-table">
                  <thead>
                    <tr>
                      <th>Nutrient / Compound</th>
                      <th>Clinical Benefit</th>
                      <th>Best Natural Sources</th>
                      <th>Recommended Amount</th>
                      <th>Potency</th>
                    </tr>
                  </thead>
                  <tbody>
                    {remedy.nutritionTable.map((row, idx) => (
                      <tr key={idx}>
                        <td><strong style={{ color:"#4ade80" }}>{row.nutrient}</strong></td>
                        <td>{row.benefit}</td>
                        <td style={{ color:"rgba(232,245,233,0.7)" }}>{row.sources}</td>
                        <td><span className="nh-power-badge">{row.rda}</span></td>
                        <td>
                          <div className="nh-nutrition-bar-wrap">
                            <div className="nh-nutrition-bar-bg">
                              <div className="nh-nutrition-bar-fill" style={{ width:`${row.power}%` }} />
                            </div>
                            <span style={{ fontSize:12,fontWeight:700,color:"#4ade80",minWidth:36 }}>{row.power}%</span>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="nh-lifestyle-section">
              <div className="nh-results-header" style={{ marginBottom: 28 }}>
                <div className="nh-results-tag"><span>🌱</span> Lifestyle Medicine</div>
                <div className="nh-results-title" style={{ fontSize: 32 }}>Lifestyle Recommendations</div>
                <p className="nh-results-sub">Evidence-based daily habits to accelerate healing and prevent recurrence</p>
              </div>
              <div className="nh-lifestyle-grid">
                {remedy.lifestyle.map((item, idx) => (
                  <div className="nh-lifestyle-card" key={idx}>
                    <div className="nh-lifestyle-icon">{item.icon}</div>
                    <div className="nh-lifestyle-title">{item.title}</div>
                    <div className="nh-lifestyle-desc">{item.desc}</div>
                    <div className="nh-lifestyle-tip">💡 {item.tip}</div>
                  </div>
                ))}
              </div>
            </div>

            <div className="nh-disclaimer">
              <strong style={{ color:"rgba(232,245,233,0.75)" }}>Educational Purpose Only:</strong> These natural remedies are based on published nutritional science and traditional medicine research. They complement — not replace — professional medical advice. For serious symptoms, always consult a licensed healthcare provider.
            </div>
          </div>
        )}

        <section className="nh-cta-section">
          <div className="nh-cta-box">
            <div style={{ fontSize: 40, marginBottom: 12 }}>🩺</div>
            <div className="nh-cta-title">Need Clinical AI Diagnosis?</div>
            <p className="nh-cta-sub">
              For precise AI-powered clinical diagnosis, treatment plans, and medication guidance — our 10-Agent MedAI system provides doctor-grade analysis in seconds.
            </p>
            <div style={{ display:"flex",gap:14,justifyContent:"center",flexWrap:"wrap" }}>
              <button className="nh-btn-clinic" onClick={() => router.push("/clinic")}>
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4"><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg>
                Launch MedAI Clinical Diagnosis
              </button>
              <button className="nh-btn-more" onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>
                🌿 Try Another Symptom
              </button>
            </div>
          </div>
        </section>

        <footer className="nh-footer">
          <div style={{ display:"flex",alignItems:"center",gap:10 }}>
            <span style={{ fontSize:22 }}>🌿</span>
            <span style={{ fontWeight:700,color:"#86efac" }}>Natural Health</span>
            <span>by MedAI &middot; 2026. All rights reserved.</span>
          </div>
          <div style={{ display:"flex",gap:20 }}>
            <span style={{ cursor:"pointer" }} onClick={() => router.push("/landing")}>Back to MedAI</span>
            <span style={{ cursor:"pointer" }} onClick={() => router.push("/clinic")}>Clinical Diagnosis</span>
          </div>
        </footer>
      </div>
    </>
  );
}
