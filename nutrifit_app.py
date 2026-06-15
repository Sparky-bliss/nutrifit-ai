import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import hashlib
import streamlit.components.v1 as components
from datetime import datetime, timedelta

st.set_page_config(
    page_title="NutriFit AI",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════
#  CSS  — dark theme + animations
# ══════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Reset / globals ── */
*, *::before, *::after { box-sizing: border-box; }
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }

/* ── App background ── */
.stApp {
    background: #030712 !important;
    background-image:
        radial-gradient(ellipse at 20% 0%,  rgba(124,58,237,.18) 0%, transparent 55%),
        radial-gradient(ellipse at 80% 10%, rgba(6,182,212,.12)  0%, transparent 50%) !important;
}
.main .block-container {
    padding-top: 1rem !important;
    max-width: 1400px !important;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] > div:first-child {
    background: linear-gradient(160deg, #0b0617 0%, #0a0f1e 60%, #03061f 100%) !important;
    border-right: 1px solid rgba(124,58,237,.25) !important;
}
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] div { color: #c4b5fd !important; }
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 { color: #ede9fe !important; }
section[data-testid="stSidebar"] input,
section[data-testid="stSidebar"] select { color: #f1f5f9 !important; background: rgba(255,255,255,.06) !important; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,.04);
    border-radius: 14px;
    padding: 5px;
    gap: 4px;
    border: 1px solid rgba(255,255,255,.07);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    color: #94a3b8 !important;
    font-weight: 600;
    font-size: .9rem;
    padding: .55rem 1.2rem;
    transition: all .25s;
    background: transparent;
}
.stTabs [data-baseweb="tab"]:hover { background: rgba(124,58,237,.15) !important; color: #c4b5fd !important; }
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #7c3aed, #06b6d4) !important;
    color: #fff !important;
    box-shadow: 0 4px 20px rgba(124,58,237,.5);
}
.stTabs [data-baseweb="tab-panel"] { padding-top: 1.5rem; }

/* ── Dataframes / tables ── */
.stDataFrame { border-radius: 12px; overflow: hidden; }
.stDataFrame > div { background: rgba(15,23,42,.8) !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0f172a; }
::-webkit-scrollbar-thumb { background: #7c3aed; border-radius: 99px; }

/* ══════════════════ ANIMATIONS ══════════════════ */
@keyframes gradientFlow {
    0%   { background-position: 0%   50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0%   50%; }
}
@keyframes float1 {
    0%,100% { transform: translate(0px,   0px)  scale(1);    }
    33%      { transform: translate(40px, -60px) scale(1.12); }
    66%      { transform: translate(-25px, 30px) scale(.9);   }
}
@keyframes float2 {
    0%,100% { transform: translate(0px,   0px)  scale(1);   }
    33%      { transform: translate(-50px, 40px) scale(.88); }
    66%      { transform: translate(35px, -45px) scale(1.1); }
}
@keyframes float3 {
    0%,100% { transform: translate(0px,   0px)  scale(1);    }
    50%      { transform: translate(20px, -30px) scale(1.08); }
}
@keyframes slideUp {
    from { opacity: 0; transform: translateY(40px); }
    to   { opacity: 1; transform: translateY(0);    }
}
@keyframes slideLeft {
    from { opacity: 0; transform: translateX(-30px); }
    to   { opacity: 1; transform: translateX(0);     }
}
@keyframes glowPulse {
    0%,100% { box-shadow: 0 0 20px rgba(124,58,237,.3); }
    50%      { box-shadow: 0 0 40px rgba(124,58,237,.7), 0 0 70px rgba(6,182,212,.3); }
}
@keyframes borderFlow {
    0%,100% { border-color: rgba(124,58,237,.5); }
    50%      { border-color: rgba(6,182,212,.7);  }
}
@keyframes shimmer {
    0%   { background-position: -800px 0; }
    100% { background-position:  800px 0; }
}
@keyframes spin { to { transform: rotate(360deg); } }
@keyframes fadeIn { from { opacity:0; } to { opacity:1; } }
@keyframes badgePop {
    0%   { transform: scale(0) rotate(-15deg); }
    70%  { transform: scale(1.15) rotate(3deg); }
    100% { transform: scale(1) rotate(0deg); }
}

/* ══════════════════ HERO ══════════════════ */
.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(-45deg, #1e1033, #0d1b4b, #130828, #042438);
    background-size: 400% 400%;
    animation: gradientFlow 12s ease infinite;
    padding: 3.5rem 2rem 3rem;
    border-radius: 24px;
    text-align: center;
    margin-bottom: 1.5rem;
    border: 1px solid rgba(124,58,237,.3);
    box-shadow: 0 0 80px rgba(124,58,237,.2), 0 20px 60px rgba(0,0,0,.5);
}
.orb {
    position: absolute;
    border-radius: 50%;
    filter: blur(60px);
    pointer-events: none;
}
.orb1 {
    width: 350px; height: 350px;
    background: rgba(124,58,237,.35);
    top: -100px; left: -80px;
    animation: float1 14s ease-in-out infinite;
}
.orb2 {
    width: 280px; height: 280px;
    background: rgba(6,182,212,.25);
    bottom: -80px; right: -60px;
    animation: float2 16s ease-in-out infinite;
}
.orb3 {
    width: 180px; height: 180px;
    background: rgba(236,72,153,.2);
    top: 20px; right: 20%;
    animation: float3 10s ease-in-out infinite;
}
.hero-badge {
    display: inline-block;
    background: rgba(124,58,237,.3);
    border: 1px solid rgba(124,58,237,.6);
    color: #c4b5fd;
    border-radius: 99px;
    padding: 5px 18px;
    font-size: .8rem;
    font-weight: 700;
    letter-spacing: .1em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
    animation: badgePop .6s cubic-bezier(.34,1.56,.64,1) .2s both;
}
.hero h1 {
    font-size: 3.5rem;
    font-weight: 900;
    margin: 0 0 .6rem 0;
    letter-spacing: -2px;
    background: linear-gradient(135deg, #ffffff 0%, #c4b5fd 40%, #67e8f9 80%, #ffffff 100%);
    background-size: 200% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: gradientFlow 4s ease infinite;
    line-height: 1.1;
}
.hero p {
    font-size: 1.05rem;
    color: rgba(203,213,225,.75);
    margin: 0 auto;
    max-width: 540px;
    line-height: 1.7;
}
.hero-chips {
    display: flex;
    justify-content: center;
    gap: .6rem;
    margin-top: 1.4rem;
    flex-wrap: wrap;
}
.hero-chip {
    background: rgba(255,255,255,.08);
    border: 1px solid rgba(255,255,255,.14);
    border-radius: 99px;
    padding: 5px 14px;
    font-size: .78rem;
    font-weight: 600;
    color: #cbd5e1;
    animation: slideUp .5s ease both;
}

/* ══════════════════ GLASS CARDS ══════════════════ */
.glass {
    background: rgba(15,23,42,.7);
    border: 1px solid rgba(148,163,184,.1);
    border-radius: 18px;
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    box-shadow: 0 8px 32px rgba(0,0,0,.4);
}

/* ══════════════════ METRIC CARDS ══════════════════ */
.mrow { display: flex; gap: 1rem; margin-bottom: 1.5rem; }
.mcard {
    flex: 1;
    background: rgba(15,23,42,.8);
    border: 1px solid rgba(148,163,184,.1);
    border-top: 3px solid;
    border-radius: 18px;
    padding: 1.4rem 1rem;
    text-align: center;
    box-shadow: 0 4px 24px rgba(0,0,0,.35);
    transition: transform .25s, box-shadow .25s;
    animation: slideUp .5s ease both;
    cursor: default;
}
.mcard:hover {
    transform: translateY(-6px);
    animation: glowPulse 2s ease infinite;
}
.mcard.v { border-top-color: #7c3aed; }
.mcard.c { border-top-color: #10b981; }
.mcard.a { border-top-color: #f59e0b; }
.mcard.r { border-top-color: #f43f5e; }
.mcard.b { border-top-color: #06b6d4; }
.mcard-ico  { font-size: 1.7rem; margin-bottom: .4rem; display: block; }
.mcard-val  { font-size: 2rem; font-weight: 800; color: #f1f5f9; line-height: 1; }
.mcard-unit { font-size: 1rem; font-weight: 400; color: #64748b; margin-left: 2px; }
.mcard-lbl  { font-size: .72rem; color: #64748b; font-weight: 700; margin-top: .45rem;
               text-transform: uppercase; letter-spacing: .07em; }

/* ══════════════════ FOOD CARDS ══════════════════ */
.fcard {
    background: rgba(15,23,42,.75);
    border: 1px solid rgba(148,163,184,.1);
    border-left: 3px solid #7c3aed;
    border-radius: 14px;
    padding: 1rem 1.15rem;
    margin-bottom: .65rem;
    box-shadow: 0 2px 12px rgba(0,0,0,.3);
    transition: all .22s cubic-bezier(.34,.12,.64,1);
    animation: slideLeft .4s ease both;
}
.fcard:hover {
    border-left-color: #06b6d4;
    transform: translateX(6px);
    box-shadow: 0 8px 28px rgba(124,58,237,.25), 0 0 0 1px rgba(6,182,212,.2);
    background: rgba(20,30,55,.85);
}
.fcard-header { display: flex; align-items: center; gap: .6rem; margin-bottom: .5rem; }
.fcard-icon   { font-size: 1.35rem; }
.fcard-name   { font-size: .97rem; font-weight: 700; color: #e2e8f0; flex: 1; }
.fcard-score  {
    background: linear-gradient(135deg, #7c3aed, #06b6d4);
    color: white;
    font-size: .7rem;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 99px;
    letter-spacing: .04em;
}
.fmacros  { display: flex; gap: .45rem; flex-wrap: wrap; }
.fp { border-radius: 8px; padding: 3px 10px; font-size: .73rem; font-weight: 700; }
.fc { background: rgba(251,191,36,.12);  color: #fbbf24; border: 1px solid rgba(251,191,36,.2); }  /* cal   */
.fp { background: rgba(16,185,129,.12);  color: #34d399; border: 1px solid rgba(16,185,129,.2); }  /* pro   */
.fk { background: rgba(59,130,246,.12);  color: #60a5fa; border: 1px solid rgba(59,130,246,.2); }  /* carb  */
.ff { background: rgba(236,72,153,.12);  color: #f472b6; border: 1px solid rgba(236,72,153,.2); }  /* fat   */

/* ══════════════════ CATEGORY BADGE ══════════════════ */
.catbadge {
    display: inline-flex;
    align-items: center;
    gap: .35rem;
    background: linear-gradient(135deg, rgba(124,58,237,.3), rgba(6,182,212,.2));
    border: 1px solid rgba(124,58,237,.4);
    color: #c4b5fd;
    border-radius: 99px;
    padding: 4px 14px;
    font-size: .73rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .07em;
    margin-bottom: .85rem;
}

/* ══════════════════ SECTION HEADER ══════════════════ */
.shdr {
    font-size: 1.2rem;
    font-weight: 800;
    color: #e2e8f0;
    margin: 1.6rem 0 .9rem;
    padding-bottom: .5rem;
    border-bottom: 1px solid rgba(148,163,184,.12);
    display: flex;
    align-items: center;
    gap: .5rem;
}
.shdr::before {
    content: '';
    display: block;
    width: 4px;
    height: 1.2rem;
    border-radius: 99px;
    background: linear-gradient(#7c3aed, #06b6d4);
}

/* ══════════════════ PROGRESS BARS ══════════════════ */
.pbar-wrap { margin: .4rem 0 .8rem; }
.pbar-row  { display: flex; align-items: center; gap: .8rem; margin-bottom: .55rem; }
.pbar-lbl  { width: 68px; font-size: .78rem; font-weight: 700; color: #94a3b8; }
.pbar-bg   { flex: 1; background: rgba(255,255,255,.07); border-radius: 99px; height: 9px; overflow: hidden; }
.pbar-fill { height: 100%; border-radius: 99px; }
.pbar-num  { width: 54px; text-align: right; font-size: .75rem; color: #64748b; font-weight: 600; }

/* ══════════════════ EMPTY STATE ══════════════════ */
.empty-state {
    text-align: center;
    padding: 4rem 1rem;
    color: #334155;
}
.empty-state .eico { font-size: 4rem; display: block; margin-bottom: 1rem; filter: grayscale(40%); }
.empty-state h3    { color: #475569; font-weight: 700; font-size: 1.1rem; }
.empty-state p     { font-size: .9rem; color: #334155; margin-top: .5rem; }

/* ══════════════════ SIDEBAR METRIC ══════════════════ */
.sb-m {
    background: rgba(124,58,237,.12);
    border: 1px solid rgba(124,58,237,.25);
    border-radius: 14px;
    padding: 1rem;
    text-align: center;
    margin: .5rem 0;
    transition: border-color .3s;
    animation: borderFlow 5s ease infinite;
}
.sb-m .val { font-size: 2rem; font-weight: 800; color: #a78bfa !important; line-height: 1; }
.sb-m .lbl { font-size: .72rem; color: #7c6ba0 !important; margin-top: .3rem; font-weight: 600;
              text-transform: uppercase; letter-spacing: .07em; }

/* ══════════════════ STAT TILES (dashboard) ══════════════════ */
.stile {
    background: rgba(15,23,42,.8);
    border: 1px solid rgba(148,163,184,.08);
    border-radius: 16px;
    padding: 1.2rem;
    text-align: center;
    position: relative;
    overflow: hidden;
    transition: transform .25s;
}
.stile::after {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(124,58,237,.06), rgba(6,182,212,.03));
    pointer-events: none;
}
.stile:hover { transform: scale(1.02); }
.stile-val  { font-size: 2.4rem; font-weight: 800; line-height: 1;
               background: linear-gradient(135deg, #a78bfa, #67e8f9);
               -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
.stile-lbl  { font-size: .75rem; color: #64748b; font-weight: 600; text-transform: uppercase;
               letter-spacing: .07em; margin-top: .4rem; }
.stile-sub  { font-size: .8rem; color: #475569; margin-top: .2rem; }

/* ══════════════════ INFO BANNER ══════════════════ */
.info-banner {
    background: linear-gradient(135deg, rgba(124,58,237,.15), rgba(6,182,212,.1));
    border: 1px solid rgba(124,58,237,.3);
    border-radius: 12px;
    padding: .85rem 1.2rem;
    color: #c4b5fd;
    font-size: .87rem;
    font-weight: 500;
    margin: .5rem 0 1rem;
}

/* ══════════════════ FOOD GRID (explorer) ══════════════════ */
.fgrid { display: grid; grid-template-columns: 1fr 1fr; gap: .65rem; }

</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
#  CONSTANTS
# ══════════════════════════════════════════════════════════
CAT_ICON  = {"protein":"🍗","dairy":"🧀","carb":"🌾","vegetable":"🥦",
              "fat":"🥑","fruit":"🍎","supplement":"💊","legume":"🫘",
              "custom":"⭐","general":"🍽️"}
CAT_COLOR = {"protein":"#ef4444","dairy":"#f59e0b","carb":"#3b82f6",
              "vegetable":"#10b981","fat":"#a78bfa","fruit":"#f97316",
              "supplement":"#06b6d4","legume":"#84cc16","custom":"#e879f9",
              "general":"#64748b"}

PLOTLY_DARK = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color="#94a3b8"),
)


# ══════════════════════════════════════════════════════════
#  DATA MODEL
# ══════════════════════════════════════════════════════════
class FoodItem:
    def __init__(self, name, calories, protein, carbs, fat, category="general"):
        self.name     = name
        self.calories = calories
        self.protein  = protein
        self.carbs    = carbs
        self.fat      = fat
        self.category = category
        self.id       = hashlib.md5(name.encode()).hexdigest()[:8]

    def protein_density(self): return round(self.protein / self.calories, 3) if self.calories else 0
    def nutrition_score(self):
        s = (self.protein * 4) + (self.protein_density() * 20)
        if self.fat > 15: s -= 5
        if self.carbs < 10: s += 5
        return round(min(max(s, 0), 100), 1)


def create_food_db():
    return [
        # ── Protein ──────────────────────────────────────────
        FoodItem("Chicken Breast, Grilled",     165, 31.0,  0.0,  3.6, "protein"),
        FoodItem("Chicken Thigh, Skinless",     209, 26.0,  0.0, 11.0, "protein"),
        FoodItem("Turkey Breast, Roasted",      170, 29.0,  0.0,  5.0, "protein"),
        FoodItem("Lean Ground Turkey (93%)",    170, 22.0,  0.0,  9.0, "protein"),
        FoodItem("Salmon Fillet",               208, 20.0,  0.0, 14.0, "protein"),
        FoodItem("Tuna, Canned in Water",       130, 28.0,  0.0,  1.0, "protein"),
        FoodItem("Tilapia Fillet",              128, 26.0,  0.0,  2.7, "protein"),
        FoodItem("Cod Fillet",                   82, 18.0,  0.0,  0.7, "protein"),
        FoodItem("Shrimp, Cooked",              100, 24.0,  0.0,  0.5, "protein"),
        FoodItem("Sardines in Olive Oil",       208, 25.0,  0.0, 11.0, "protein"),
        FoodItem("Lean Beef Steak",             250, 26.0,  0.0, 15.0, "protein"),
        FoodItem("Ground Beef, 93% Lean",       218, 24.0,  0.0, 13.0, "protein"),
        FoodItem("Pork Tenderloin",             136, 24.0,  0.0,  4.0, "protein"),
        FoodItem("Lamb Leg, Roasted",           218, 29.0,  0.0, 11.0, "protein"),
        FoodItem("Eggs, Whole (2 large)",       155, 13.0,  1.1, 11.0, "protein"),
        FoodItem("Egg Whites (4 large)",         68, 14.0,  1.0,  0.0, "protein"),
        # ── Dairy ────────────────────────────────────────────
        FoodItem("Greek Yogurt, Plain",         100, 17.0,  6.0,  0.0, "dairy"),
        FoodItem("Cottage Cheese, 2%",          110, 13.0,  5.0,  4.5, "dairy"),
        FoodItem("Skim Milk, 240ml",             83,  8.0, 12.0,  0.2, "dairy"),
        FoodItem("Whole Milk, 240ml",           150,  8.0, 12.0,  8.0, "dairy"),
        FoodItem("Mozzarella, Part-Skim",       170, 16.0,  2.0, 10.0, "dairy"),
        FoodItem("Kefir, Plain",                 99,  9.0, 11.0,  2.0, "dairy"),
        FoodItem("Ricotta Cheese, Part-Skim",   170, 14.0,  6.0, 10.0, "dairy"),
        # ── Legumes ──────────────────────────────────────────
        FoodItem("Black Beans, Cooked",         227,  15.0, 41.0, 0.9, "legume"),
        FoodItem("Chickpeas, Cooked",           269,  14.5, 45.0, 4.2, "legume"),
        FoodItem("Red Lentils, Cooked",         230,  18.0, 40.0, 0.8, "legume"),
        FoodItem("Edamame, Shelled",            188,  18.5, 14.0, 8.0, "legume"),
        FoodItem("Extra Firm Tofu",              94,  10.0,  2.3, 5.3, "legume"),
        FoodItem("Tempeh",                      193,  19.0, 10.0, 11.0, "legume"),
        FoodItem("Kidney Beans, Cooked",        225,  15.0, 40.0, 0.9, "legume"),
        # ── Carbs ────────────────────────────────────────────
        FoodItem("Brown Rice, Cooked",          215,   5.0, 45.0, 1.5, "carb"),
        FoodItem("White Rice, Cooked",          206,   4.3, 45.0, 0.4, "carb"),
        FoodItem("Quinoa, Cooked",              222,   8.0, 39.0, 4.0, "carb"),
        FoodItem("Rolled Oats, Dry",            150,   5.0, 27.0, 3.0, "carb"),
        FoodItem("Sweet Potato, Baked",         103,   2.0, 24.0, 0.2, "carb"),
        FoodItem("Whole Wheat Bread, 2 slices", 160,   8.0, 30.0, 2.5, "carb"),
        FoodItem("Whole Wheat Pasta, Cooked",   174,   7.5, 37.0, 0.8, "carb"),
        FoodItem("Barley, Cooked",              193,   3.5, 44.0, 0.7, "carb"),
        FoodItem("Corn Tortilla, 2 medium",     116,   3.0, 24.0, 1.5, "carb"),
        FoodItem("Russet Potato, Baked",        161,   4.3, 37.0, 0.2, "carb"),
        # ── Vegetables ───────────────────────────────────────
        FoodItem("Broccoli",                     55,   3.7, 11.0, 0.6, "vegetable"),
        FoodItem("Spinach",                      23,   2.9,  3.6, 0.4, "vegetable"),
        FoodItem("Kale",                         33,   2.9,  6.7, 0.5, "vegetable"),
        FoodItem("Bell Pepper, Red",             31,   1.0,  7.0, 0.3, "vegetable"),
        FoodItem("Asparagus",                    27,   3.0,  5.0, 0.2, "vegetable"),
        FoodItem("Zucchini",                     17,   1.2,  3.1, 0.3, "vegetable"),
        FoodItem("Mushrooms, White",             22,   3.1,  3.3, 0.3, "vegetable"),
        FoodItem("Cucumber",                     16,   0.7,  3.6, 0.1, "vegetable"),
        FoodItem("Brussels Sprouts",             43,   3.4,  8.9, 0.3, "vegetable"),
        FoodItem("Cauliflower",                  25,   2.0,  5.3, 0.1, "vegetable"),
        FoodItem("Green Beans",                  31,   1.8,  7.1, 0.2, "vegetable"),
        FoodItem("Cherry Tomatoes",              27,   1.3,  5.8, 0.3, "vegetable"),
        # ── Healthy Fats ─────────────────────────────────────
        FoodItem("Avocado, Half",               120,   1.5,  6.0, 11.0, "fat"),
        FoodItem("Almonds, 28g",                164,   6.0,  6.0, 14.0, "fat"),
        FoodItem("Walnuts, 28g",                185,   4.3,  3.9, 18.5, "fat"),
        FoodItem("Peanut Butter, 2 tbsp",       191,   7.0,  7.0, 16.0, "fat"),
        FoodItem("Olive Oil, 1 tbsp",           119,   0.0,  0.0, 13.5, "fat"),
        FoodItem("Chia Seeds, 2 tbsp",          138,   5.0, 12.0,  9.0, "fat"),
        FoodItem("Flaxseeds, 2 tbsp",            74,   2.5,  4.0,  6.0, "fat"),
        FoodItem("Sunflower Seeds, 28g",        165,   5.5,  7.0, 14.0, "fat"),
        # ── Fruit ────────────────────────────────────────────
        FoodItem("Apple, Medium",                95,   0.5, 25.0,  0.3, "fruit"),
        FoodItem("Banana, Medium",              105,   1.3, 27.0,  0.4, "fruit"),
        FoodItem("Blueberries, 100g",            57,   0.7, 14.0,  0.3, "fruit"),
        FoodItem("Strawberries, 100g",           33,   0.7,  7.7,  0.3, "fruit"),
        FoodItem("Orange, Medium",               62,   1.2, 15.4,  0.2, "fruit"),
        FoodItem("Mango, Sliced 100g",           60,   0.8, 15.0,  0.4, "fruit"),
        FoodItem("Grapes, 100g",                 69,   0.6, 18.0,  0.2, "fruit"),
        FoodItem("Watermelon, 100g",             30,   0.6,  7.6,  0.2, "fruit"),
        # ── Supplements ──────────────────────────────────────
        FoodItem("Whey Protein Shake",          120,  24.0,  3.0,  1.5, "supplement"),
        FoodItem("Casein Protein Shake",        110,  22.0,  4.0,  1.0, "supplement"),
        FoodItem("Creatine, 5g",                  0,   0.0,  0.0,  0.0, "supplement"),
        FoodItem("BCAA Drink",                   20,   5.0,  0.0,  0.0, "supplement"),
    ]


# ══════════════════════════════════════════════════════════
#  NUTRITION LOGIC
# ══════════════════════════════════════════════════════════
def calc_bmr(w, h, age, gender):
    return (10*w + 6.25*h - 5*age + 5) if gender == "Male" else (10*w + 6.25*h - 5*age - 161)

def calc_all(w, h, age, activity, goal, gender):
    mults = {"Sedentary":1.2,"Light":1.375,"Moderate":1.55,"Active":1.725,"Very Active":1.9}
    bmr  = calc_bmr(w, h, age, gender)
    tdee = bmr * mults.get(activity, 1.55)
    adj  = -500 if "Fat Loss" in goal else (300 if "Muscle Gain" in goal else 0)
    return int(bmr), int(tdee), int(tdee + adj)

def calc_macros(cals, goal, weight):
    ppk = 2.2 if "Fat Loss" in goal else (1.8 if "Muscle" in goal else 1.6)
    pro_g  = ppk * weight
    pro_c  = pro_g * 4
    cp     = 0.30 if "Fat Loss" in goal else (0.50 if "Muscle" in goal else 0.40)
    rem    = cals - pro_c
    return {"protein": round(pro_g), "carbs": round(rem * cp / 4), "fat": round(rem * (1-cp) / 9)}

def calc_bmi(weight, height_cm):
    h = height_cm / 100
    bmi = weight / (h * h)
    if bmi < 18.5: cat = "Underweight"
    elif bmi < 25: cat = "Normal"
    elif bmi < 30: cat = "Overweight"
    else:          cat = "Obese"
    return round(bmi, 1), cat

def generate_plan(foods, limit, goal, excluded_ids=None):
    excluded_ids = excluded_ids or set()
    key = (lambda f: f.protein_density()) if "Fat Loss" in goal else \
          (lambda f: f.protein)           if "Muscle"   in goal else \
          (lambda f: f.nutrition_score())
    sel, total = [], 0
    for f in sorted(foods, key=key, reverse=True):
        if f.id in excluded_ids:
            continue
        if f.calories == 0:          # skip zero-cal supplements in auto-plan
            continue
        if total + f.calories <= limit:
            sel.append(f); total += f.calories
    return sel, total


# ══════════════════════════════════════════════════════════
#  PLOTLY CHARTS  (all dark-themed)
# ══════════════════════════════════════════════════════════
def chart_macro_donut(pro, carb, fat):
    total = pro*4 + carb*4 + fat*9 or 1
    fig = go.Figure(go.Pie(
        labels=["Protein","Carbs","Fat"],
        values=[pro*4, carb*4, fat*9],
        hole=.65,
        marker=dict(colors=["#10b981","#3b82f6","#f59e0b"],
                    line=dict(color="#030712", width=3)),
        textinfo="percent", textfont_size=13,
        hovertemplate="<b>%{label}</b><br>%{value:.0f} kcal  ·  %{percent}<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_DARK, height=280, showlegend=True,
        margin=dict(t=10, b=30, l=10, r=10),
        legend=dict(orientation="h", y=-.12, x=.5, xanchor="center",
                    font=dict(size=12, color="#94a3b8")),
        annotations=[dict(text=f"<b>{total:.0f}</b><br>kcal",
                          x=.5, y=.5, showarrow=False,
                          font=dict(size=20, color="#e2e8f0", family="Inter"))])
    return fig

def chart_gauge(planned, target, title="Calories"):
    pct   = min(planned / target, 1.3) if target else 0
    color = "#10b981" if pct <= .95 else ("#f59e0b" if pct <= 1.05 else "#ef4444")
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=planned,
        delta=dict(reference=target, valueformat=".0f",
                   increasing=dict(color="#ef4444"), decreasing=dict(color="#10b981")),
        number=dict(suffix=" kcal", font=dict(size=26, color="#e2e8f0", family="Inter")),
        gauge=dict(
            axis=dict(range=[0, target*1.3], tickcolor="#334155",
                      tickfont=dict(size=10, color="#475569")),
            bar=dict(color=color, thickness=.28),
            bgcolor="rgba(255,255,255,.04)",
            borderwidth=0,
            steps=[
                dict(range=[0, target*.8],  color="rgba(16,185,129,.08)"),
                dict(range=[target*.8, target], color="rgba(16,185,129,.15)"),
                dict(range=[target, target*1.3], color="rgba(239,68,68,.08)"),
            ],
            threshold=dict(line=dict(color="#7c3aed", width=3), thickness=.75, value=target),
        ),
        title=dict(text=title, font=dict(size=13, color="#64748b", family="Inter")),
    ))
    fig.update_layout(**PLOTLY_DARK, height=260, margin=dict(t=50, b=0, l=30, r=30))
    return fig

def chart_bmi_gauge(bmi):
    color = "#3b82f6" if bmi < 18.5 else ("#10b981" if bmi < 25 else ("#f59e0b" if bmi < 30 else "#ef4444"))
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=bmi,
        number=dict(font=dict(size=36, color=color, family="Inter"), suffix=" BMI"),
        gauge=dict(
            axis=dict(range=[10, 40], tickvals=[18.5,25,30],
                      ticktext=["18.5","25","30"], tickcolor="#334155",
                      tickfont=dict(color="#475569", size=10)),
            bar=dict(color=color, thickness=.3),
            bgcolor="rgba(255,255,255,.04)",
            borderwidth=0,
            steps=[
                dict(range=[10,18.5], color="rgba(59,130,246,.12)"),
                dict(range=[18.5,25], color="rgba(16,185,129,.12)"),
                dict(range=[25,30],   color="rgba(245,158,11,.12)"),
                dict(range=[30,40],   color="rgba(239,68,68,.12)"),
            ],
        ),
        title=dict(text="Body Mass Index", font=dict(size=13, color="#64748b", family="Inter")),
    ))
    fig.update_layout(**PLOTLY_DARK, height=260, margin=dict(t=50, b=0, l=20, r=20))
    return fig

def chart_calories_bar(plan):
    names  = [f.name for f in plan]
    cals   = [f.calories for f in plan]
    colors = [CAT_COLOR.get(f.category, "#64748b") for f in plan]
    fig = go.Figure(go.Bar(
        y=names, x=cals, orientation="h",
        marker=dict(color=colors, line=dict(width=0),
                    pattern=dict(shape="")),
        text=[f" {c} kcal" for c in cals], textposition="outside",
        textfont=dict(color="#94a3b8", size=11),
        hovertemplate="<b>%{y}</b><br>%{x} kcal<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_DARK,
        height=max(300, len(plan)*38),
        margin=dict(t=10, b=20, l=10, r=90),
        xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,.05)", title="Calories",
                   color="#475569"),
        yaxis=dict(showgrid=False, color="#94a3b8"),
    )
    return fig

def chart_macro_stacked(plan):
    cats  = [f.name for f in plan]
    pros  = [f.protein for f in plan]
    carbs = [f.carbs   for f in plan]
    fats  = [f.fat     for f in plan]
    fig = go.Figure()
    fig.add_trace(go.Bar(name="Protein", y=cats, x=pros,  orientation="h",
                         marker_color="#10b981",
                         hovertemplate="%{x:.1f}g protein<extra></extra>"))
    fig.add_trace(go.Bar(name="Carbs",   y=cats, x=carbs, orientation="h",
                         marker_color="#3b82f6",
                         hovertemplate="%{x:.1f}g carbs<extra></extra>"))
    fig.add_trace(go.Bar(name="Fat",     y=cats, x=fats,  orientation="h",
                         marker_color="#f59e0b",
                         hovertemplate="%{x:.1f}g fat<extra></extra>"))
    fig.update_layout(**PLOTLY_DARK, barmode="stack",
        height=max(300, len(plan)*38),
        margin=dict(t=40, b=20, l=10, r=20),
        legend=dict(orientation="h", y=1.05, x=0, font=dict(color="#94a3b8")),
        xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,.05)", title="Grams",
                   color="#475569"),
        yaxis=dict(showgrid=False, color="#94a3b8"),
    )
    return fig

def chart_protein_scatter(foods):
    df = pd.DataFrame([{
        "Food": f.name, "Calories": f.calories,
        "Protein Density": f.protein_density(),
        "Category": f.category.capitalize(),
        "Score": f.nutrition_score(),
        "Protein (g)": f.protein,
    } for f in foods])
    fig = px.scatter(df, x="Calories", y="Protein Density",
                     color="Category", size="Score",
                     hover_name="Food",
                     hover_data={"Protein (g)": True, "Score": True},
                     color_discrete_map={c.capitalize(): v for c,v in CAT_COLOR.items()},
                     size_max=22)
    fig.update_layout(**PLOTLY_DARK, height=400,
        margin=dict(t=20, b=20, l=20, r=20),
        legend=dict(font=dict(color="#94a3b8"), bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,.05)", color="#475569"),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,.05)", color="#475569"),
    )
    fig.update_traces(marker=dict(line=dict(width=1, color="rgba(255,255,255,.15)")))
    return fig

def chart_weekly_projection(target, goal):
    days  = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
    noise = np.array([0, -80, 60, -40, 120, 200, -100])
    if "Fat Loss" in goal:  noise -= 50
    if "Muscle"   in goal:  noise += 60
    actual = [max(target + n, target - 200) for n in noise]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=days, y=[target]*7, mode="lines",
        name="Target", line=dict(color="#7c3aed", width=2, dash="dot"),
        hovertemplate="Target: %{y} kcal<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=days, y=actual, mode="lines+markers",
        name="Projected", fill="tozeroy",
        fillcolor="rgba(16,185,129,.08)",
        line=dict(color="#10b981", width=2.5),
        marker=dict(size=8, color="#10b981",
                    line=dict(width=2, color="#030712")),
        hovertemplate="%{x}: <b>%{y} kcal</b><extra></extra>",
    ))
    fig.update_layout(**PLOTLY_DARK, height=280,
        margin=dict(t=40, b=20, l=20, r=20),
        legend=dict(orientation="h", y=1.08, font=dict(color="#94a3b8"),
                    bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(showgrid=False, color="#475569"),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,.05)",
                   color="#475569", title="kcal"),
    )
    return fig

def chart_category_pie(foods):
    from collections import Counter
    counts = Counter(f.category for f in foods)
    fig = go.Figure(go.Pie(
        labels=[c.capitalize() for c in counts.keys()],
        values=list(counts.values()),
        hole=.5,
        marker=dict(colors=[CAT_COLOR.get(c,"#64748b") for c in counts.keys()],
                    line=dict(color="#030712", width=2)),
        textfont_size=12,
        hovertemplate="<b>%{label}</b><br>%{value} foods<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_DARK, height=280, showlegend=True,
        legend=dict(orientation="v", font=dict(size=11, color="#94a3b8"),
                    bgcolor="rgba(0,0,0,0)"),
        margin=dict(t=10,b=10,l=10,r=10),
    )
    return fig

def chart_radar(food):
    cats   = ["Protein","Calories","Carbs","Fat","Score","Density×100"]
    maxes  = [35, 300, 50, 25, 100, 30]
    vals   = [food.protein, food.calories, food.carbs, food.fat,
               food.nutrition_score(), food.protein_density()*100]
    normed = [min(v/m, 1)*100 for v,m in zip(vals,maxes)]
    normed.append(normed[0])
    cats.append(cats[0])
    fig = go.Figure(go.Scatterpolar(
        r=normed, theta=cats, fill="toself",
        fillcolor="rgba(124,58,237,.2)",
        line=dict(color="#7c3aed", width=2),
        marker=dict(color="#a78bfa", size=6),
    ))
    fig.update_layout(**PLOTLY_DARK, height=300,
        polar=dict(
            bgcolor="rgba(255,255,255,.03)",
            radialaxis=dict(visible=True, range=[0,100], showticklabels=False,
                            gridcolor="rgba(255,255,255,.08)"),
            angularaxis=dict(color="#94a3b8", gridcolor="rgba(255,255,255,.08)"),
        ),
        margin=dict(t=20,b=20,l=40,r=40),
    )
    return fig


# ══════════════════════════════════════════════════════════
#  HTML HELPERS
# ══════════════════════════════════════════════════════════
def fcard(f, excluded=False):
    score  = f.nutrition_score()
    dim    = "opacity:.4; filter:grayscale(60%);" if excluded else ""
    badge  = '<span style="background:#ef444422;border:1px solid #ef444455;color:#f87171;border-radius:99px;padding:2px 8px;font-size:.68rem;font-weight:700;margin-left:.4rem">excluded</span>' if excluded else ""
    return f"""
<div class="fcard" style="{dim}">
  <div class="fcard-header">
    <span class="fcard-icon">{CAT_ICON.get(f.category,'🍽️')}</span>
    <span class="fcard-name">{f.name}{badge}</span>
    <span class="fcard-score">{score}</span>
  </div>
  <div class="fmacros">
    <span class="fp fc">{f.calories} kcal</span>
    <span class="fp">{f.protein}g protein</span>
    <span class="fp fk">{f.carbs}g carbs</span>
    <span class="fp ff">{f.fat}g fat</span>
  </div>
</div>"""

def pbar(label, val, max_v, color):
    pct = min(int(val/max_v*100), 100) if max_v else 0
    return f"""<div class="pbar-row">
  <span class="pbar-lbl">{label}</span>
  <div class="pbar-bg"><div class="pbar-fill" style="width:{pct}%;background:{color};"></div></div>
  <span class="pbar-num">{val:.0f}g</span>
</div>"""

def mcard(val, unit, label, icon, cls):
    return (f'<div class="mcard {cls}">'
            f'<span class="mcard-ico">{icon}</span>'
            f'<div class="mcard-val">{val}<span class="mcard-unit">{unit}</span></div>'
            f'<div class="mcard-lbl">{label}</div></div>')


# ══════════════════════════════════════════════════════════
#  ANIMATED COUNTER COMPONENT
# ══════════════════════════════════════════════════════════
def animated_counters(bmr, tdee, target):
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@600;800&display=swap');
.acgrid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1rem;
    font-family: 'Inter', sans-serif;
}}
.actile {{
    background: rgba(15,23,42,.85);
    border: 1px solid rgba(124,58,237,.25);
    border-radius: 16px;
    padding: 1.4rem 1rem;
    text-align: center;
    position: relative;
    overflow: hidden;
    transition: transform .25s;
}}
.actile:hover {{ transform: scale(1.03); }}
.actile::before {{
    content:'';
    position:absolute;
    inset:0;
    background: linear-gradient(135deg, rgba(124,58,237,.08), rgba(6,182,212,.04));
    pointer-events:none;
}}
.acval {{
    font-size: 2.4rem;
    font-weight: 800;
    background: linear-gradient(135deg, #a78bfa, #67e8f9);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1;
}}
.aclbl {{
    font-size: .7rem;
    color: #475569;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .09em;
    margin-top: .4rem;
}}
.acsub {{
    font-size: .8rem;
    color: #334155;
    margin-top: .2rem;
}}
</style>
<div class="acgrid">
  <div class="actile">
    <div class="acval" id="c-bmr">—</div>
    <div class="aclbl">Basal Metabolic Rate</div>
    <div class="acsub">kcal / day at rest</div>
  </div>
  <div class="actile">
    <div class="acval" id="c-tdee">—</div>
    <div class="aclbl">Total Daily Energy</div>
    <div class="acsub">kcal with activity</div>
  </div>
  <div class="actile">
    <div class="acval" id="c-tgt">—</div>
    <div class="aclbl">Daily Target</div>
    <div class="acsub">kcal for your goal</div>
  </div>
</div>
<script>
function counter(id, end, dur) {{
  const el = document.getElementById(id);
  const fps = 60, frames = dur / (1000/fps);
  const step = end / frames;
  let cur = 0, f = 0;
  const t = setInterval(() => {{
    cur += step; f++;
    if (f >= frames) {{ cur = end; clearInterval(t); }}
    el.textContent = Math.round(cur).toLocaleString();
  }}, 1000/fps);
}}
counter('c-bmr',  {bmr},    900);
counter('c-tdee', {tdee},  1100);
counter('c-tgt',  {target}, 1300);
</script>
"""


# ══════════════════════════════════════════════════════════
#  SESSION STATE
# ══════════════════════════════════════════════════════════
if "foods"    not in st.session_state: st.session_state.foods    = create_food_db()
if "plan"     not in st.session_state: st.session_state.plan     = None
if "tcal"     not in st.session_state: st.session_state.tcal     = 0
if "compare"  not in st.session_state: st.session_state.compare  = []
if "excluded" not in st.session_state: st.session_state.excluded = set()


# ══════════════════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🥗 NutriFit AI")
    st.markdown("---")

    st.markdown("**Profile**")
    age    = st.number_input("Age",         16, 100, 25)
    gender = st.selectbox("Gender", ["Male","Female"])
    c1, c2 = st.columns(2)
    with c1: weight = st.number_input("Weight (kg)", 40, 200, 75)
    with c2: height = st.number_input("Height (cm)", 140, 220, 175)

    st.markdown("**Activity Level**")
    activity = st.select_slider("", ["Sedentary","Light","Moderate","Active","Very Active"],
                                value="Moderate", label_visibility="collapsed")
    st.markdown("**Goal**")
    goal = st.radio("", ["Fat Loss / Cut","Maintain Weight","Muscle Gain / Bulk"],
                    label_visibility="collapsed")

    st.markdown("---")
    bmr, tdee, target = calc_all(weight, height, age, activity, goal, gender)
    bmi, bmi_cat = calc_bmi(weight, height)

    st.markdown(f"""
    <div class="sb-m">
      <div class="val">{target:,}</div>
      <div class="lbl">Calorie Target</div>
    </div>
    <div style="display:flex;gap:.5rem">
      <div class="sb-m" style="flex:1">
        <div class="val" style="font-size:1.4rem">{bmr:,}</div>
        <div class="lbl">BMR</div>
      </div>
      <div class="sb-m" style="flex:1">
        <div class="val" style="font-size:1.4rem">{tdee:,}</div>
        <div class="lbl">TDEE</div>
      </div>
    </div>
    <div class="sb-m" style="margin-top:.5rem">
      <div class="val" style="font-size:1.6rem">{bmi}</div>
      <div class="lbl">BMI · {bmi_cat}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")
    gen = st.button("✨ Generate Meal Plan", use_container_width=True, type="primary")
    if gen:
        p, tc = generate_plan(st.session_state.foods, target, goal,
                              st.session_state.excluded)
        st.session_state.plan  = p
        st.session_state.tcal  = tc
        st.balloons()


# ══════════════════════════════════════════════════════════
#  HERO
# ══════════════════════════════════════════════════════════
st.markdown(f"""
<div class="hero">
  <div class="orb orb1"></div>
  <div class="orb orb2"></div>
  <div class="orb orb3"></div>
  <div class="hero-badge">🤖 AI-Powered Nutrition</div>
  <h1>NutriFit AI</h1>
  <p>Science-backed meal planning, macro tracking, and body analytics — built for real results.</p>
  <div class="hero-chips">
    <span class="hero-chip" style="animation-delay:.1s">🧬 BMR Calculator</span>
    <span class="hero-chip" style="animation-delay:.2s">🍽️ Smart Meal Plans</span>
    <span class="hero-chip" style="animation-delay:.3s">📊 Macro Tracking</span>
    <span class="hero-chip" style="animation-delay:.4s">💪 Goal Optimizer</span>
    <span class="hero-chip" style="animation-delay:.5s">🔍 Food Explorer</span>
  </div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
#  TABS
# ══════════════════════════════════════════════════════════
t1, t2, t3, t4, t5 = st.tabs([
    "🏠  Dashboard", "🍽️  Meal Plan",
    "📊  Analysis",  "💪  Body Metrics",
    "🔍  Food Explorer",
])


# ════════════════════════════════════════════════
#  TAB 1 — DASHBOARD
# ════════════════════════════════════════════════
with t1:
    # Animated calorie counters
    components.html(animated_counters(bmr, tdee, target), height=160)

    plan = st.session_state.plan

    if plan:
        t_pro  = sum(f.protein for f in plan)
        t_carb = sum(f.carbs   for f in plan)
        t_fat  = sum(f.fat     for f in plan)
        t_cal  = st.session_state.tcal
        gap    = target - t_cal
        macros = calc_macros(target, goal, weight)

        st.markdown(f"""
        <div class="mrow">
          {mcard(f"{t_cal:,}","kcal","Planned Calories","🔥","v")}
          {mcard(f"{t_pro:.0f}","g","Total Protein","💪","c")}
          {mcard(f"{t_carb:.0f}","g","Total Carbs","🌾","a")}
          {mcard(f"{t_fat:.0f}","g","Total Fat","🥑","r")}
          {mcard(str(len(plan)),"","Foods Selected","🍽️","b")}
        </div>
        """, unsafe_allow_html=True)

        col_l, col_r = st.columns([1,1])
        with col_l:
            st.markdown('<div class="shdr">Macro Split</div>', unsafe_allow_html=True)
            st.plotly_chart(chart_macro_donut(t_pro, t_carb, t_fat), use_container_width=True, key="dash_donut")
        with col_r:
            st.markdown('<div class="shdr">Weekly Calorie Projection</div>', unsafe_allow_html=True)
            st.plotly_chart(chart_weekly_projection(target, goal), use_container_width=True, key="dash_weekly")

        info_col = "🟢 On track!" if abs(gap) < 100 else (f"🔵 {gap} kcal under target — consider adding a snack." if gap > 0 else f"🔴 {abs(gap)} kcal over target.")
        st.markdown(f'<div class="info-banner">{info_col}</div>', unsafe_allow_html=True)

    else:
        col_l, col_r = st.columns([1,1])
        with col_l:
            st.markdown('<div class="shdr">Food Database Overview</div>', unsafe_allow_html=True)
            st.plotly_chart(chart_category_pie(st.session_state.foods), use_container_width=True, key="dash_catpie")
        with col_r:
            st.markdown('<div class="shdr">Protein Density Map</div>', unsafe_allow_html=True)
            st.plotly_chart(chart_protein_scatter(st.session_state.foods), use_container_width=True, key="dash_scatter")

        st.markdown("""
        <div class="empty-state">
          <span class="eico">👈</span>
          <h3>Set your profile and generate a meal plan</h3>
          <p>Use the sidebar to enter your stats and hit <strong>✨ Generate Meal Plan</strong>.</p>
        </div>""", unsafe_allow_html=True)


# ════════════════════════════════════════════════
#  TAB 2 — MEAL PLAN
# ════════════════════════════════════════════════
with t2:
    plan = st.session_state.plan
    if not plan:
        st.markdown("""<div class="empty-state">
          <span class="eico">🍽️</span>
          <h3>No meal plan yet</h3>
          <p>Generate one from the sidebar to see your personalized plan.</p>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown('<div class="shdr">Your Personalized Meal Plan</div>', unsafe_allow_html=True)

        cats = {}
        for f in plan:
            cats.setdefault(f.category, []).append(f)

        col_a, col_b = st.columns(2)
        for i, (cat, foods) in enumerate(cats.items()):
            col = col_a if i % 2 == 0 else col_b
            with col:
                icon = CAT_ICON.get(cat, "🍽️")
                st.markdown(f'<div class="catbadge">{icon} {cat.capitalize()}</div>', unsafe_allow_html=True)
                for f in foods:
                    st.markdown(fcard(f), unsafe_allow_html=True)

        st.markdown('<div class="shdr">Nutrition Table</div>', unsafe_allow_html=True)
        df = pd.DataFrame([{
            "Food": f.name, "Category": f.category.capitalize(),
            "Calories": f.calories, "Protein (g)": f.protein,
            "Carbs (g)": f.carbs,   "Fat (g)": f.fat,
            "Score": f.nutrition_score(),
        } for f in plan])
        st.dataframe(
            df.style
              .bar(subset=["Score"],    color="#7c3aed", vmin=0, vmax=100)
              .bar(subset=["Calories"], color="#ef4444", vmin=0)
              .format({"Score":"{:.1f}", "Protein (g)":"{:.1f}",
                       "Carbs (g)":"{:.1f}", "Fat (g)":"{:.1f}"}),
            use_container_width=True, hide_index=True,
        )


# ════════════════════════════════════════════════
#  TAB 3 — ANALYSIS
# ════════════════════════════════════════════════
with t3:
    plan = st.session_state.plan
    if not plan:
        st.markdown("""<div class="empty-state">
          <span class="eico">📊</span>
          <h3>Generate a meal plan first</h3>
          <p>Analysis charts will appear here once you have a plan.</p>
        </div>""", unsafe_allow_html=True)
    else:
        t_pro  = sum(f.protein for f in plan)
        t_carb = sum(f.carbs   for f in plan)
        t_fat  = sum(f.fat     for f in plan)
        macros = calc_macros(target, goal, weight)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="shdr">Calorie Goal Tracker</div>', unsafe_allow_html=True)
            st.plotly_chart(chart_gauge(st.session_state.tcal, target), use_container_width=True, key="an_gauge")
        with c2:
            st.markdown('<div class="shdr">Macro Targets vs Actual</div>', unsafe_allow_html=True)
            st.markdown(f"""<div class="pbar-wrap">
              {pbar("Protein", t_pro,  macros["protein"], "#10b981")}
              {pbar("Carbs",   t_carb, macros["carbs"],   "#3b82f6")}
              {pbar("Fat",     t_fat,  macros["fat"],     "#f59e0b")}
            </div>""", unsafe_allow_html=True)
            r1, r2, r3 = st.columns(3)
            r1.metric("Protein target", f"{macros['protein']}g",
                      f"{t_pro-macros['protein']:+.0f}g")
            r2.metric("Carbs target",   f"{macros['carbs']}g",
                      f"{t_carb-macros['carbs']:+.0f}g")
            r3.metric("Fat target",     f"{macros['fat']}g",
                      f"{t_fat-macros['fat']:+.0f}g")

        st.markdown('<div class="shdr">Calories by Food</div>', unsafe_allow_html=True)
        st.plotly_chart(chart_calories_bar(plan), use_container_width=True, key="an_calbar")

        st.markdown('<div class="shdr">Macro Breakdown per Food</div>', unsafe_allow_html=True)
        st.plotly_chart(chart_macro_stacked(plan), use_container_width=True, key="an_macrobar")

        st.markdown('<div class="shdr">Protein Density vs Calories (All Foods)</div>', unsafe_allow_html=True)
        st.plotly_chart(chart_protein_scatter(st.session_state.foods), use_container_width=True, key="an_scatter")


# ════════════════════════════════════════════════
#  TAB 4 — BODY METRICS
# ════════════════════════════════════════════════
with t4:
    st.markdown('<div class="shdr">Body Metrics Overview</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([1, 1])
    with c1:
        st.plotly_chart(chart_bmi_gauge(bmi), use_container_width=True, key="body_bmi")

        bmi_colors = {"Underweight":"#3b82f6","Normal":"#10b981",
                      "Overweight":"#f59e0b","Obese":"#ef4444"}
        bc = bmi_colors.get(bmi_cat, "#64748b")
        st.markdown(f"""
        <div style="text-align:center; padding:.5rem 0 1.5rem;">
          <span style="background:{bc}22; border:1px solid {bc}55; color:{bc};
                       border-radius:99px; padding:6px 20px; font-weight:700; font-size:.9rem;">
            {bmi_cat}
          </span>
        </div>""", unsafe_allow_html=True)

        healthy_low  = round(18.5 * (height/100)**2, 1)
        healthy_high = round(24.9 * (height/100)**2, 1)
        st.markdown(f"""
        <div class="glass" style="padding:1.2rem; margin-top:.5rem;">
          <div style="color:#94a3b8; font-size:.75rem; font-weight:700;
                      text-transform:uppercase; letter-spacing:.07em; margin-bottom:.8rem;">
            Health Targets
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:.8rem;">
            <div>
              <div style="color:#64748b; font-size:.72rem; font-weight:600;">Healthy Weight Range</div>
              <div style="color:#e2e8f0; font-size:1.1rem; font-weight:700; margin-top:.2rem;">
                {healthy_low} – {healthy_high} kg
              </div>
            </div>
            <div>
              <div style="color:#64748b; font-size:.72rem; font-weight:600;">Current Weight</div>
              <div style="color:#e2e8f0; font-size:1.1rem; font-weight:700; margin-top:.2rem;">
                {weight} kg
              </div>
            </div>
          </div>
        </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="shdr" style="margin-top:0">Weekly Calorie Plan</div>',
                    unsafe_allow_html=True)
        st.plotly_chart(chart_weekly_projection(target, goal), use_container_width=True, key="body_weekly")

        macros = calc_macros(target, goal, weight)
        st.markdown(f"""
        <div class="glass" style="padding:1.2rem; margin-top:.5rem;">
          <div style="color:#94a3b8; font-size:.75rem; font-weight:700;
                      text-transform:uppercase; letter-spacing:.07em; margin-bottom:1rem;">
            Recommended Daily Macros
          </div>
          <div style="display:grid; grid-template-columns:repeat(3,1fr); gap:.8rem; text-align:center;">
            <div style="background:rgba(16,185,129,.1);border:1px solid rgba(16,185,129,.2);
                        border-radius:12px; padding:.8rem;">
              <div style="color:#10b981; font-size:1.5rem; font-weight:800;">{macros['protein']}g</div>
              <div style="color:#64748b; font-size:.7rem; font-weight:700; margin-top:.2rem;">PROTEIN</div>
            </div>
            <div style="background:rgba(59,130,246,.1);border:1px solid rgba(59,130,246,.2);
                        border-radius:12px; padding:.8rem;">
              <div style="color:#60a5fa; font-size:1.5rem; font-weight:800;">{macros['carbs']}g</div>
              <div style="color:#64748b; font-size:.7rem; font-weight:700; margin-top:.2rem;">CARBS</div>
            </div>
            <div style="background:rgba(245,158,11,.1);border:1px solid rgba(245,158,11,.2);
                        border-radius:12px; padding:.8rem;">
              <div style="color:#f59e0b; font-size:1.5rem; font-weight:800;">{macros['fat']}g</div>
              <div style="color:#64748b; font-size:.7rem; font-weight:700; margin-top:.2rem;">FAT</div>
            </div>
          </div>
        </div>""", unsafe_allow_html=True)

    # Calorie surplus/deficit timeline
    st.markdown('<div class="shdr">Goal Timeline Estimate</div>', unsafe_allow_html=True)
    if "Fat Loss" in goal:
        weekly_change = -0.5
        target_change_kg = -5
        weeks = abs(target_change_kg / weekly_change)
        note  = f"At a 500 kcal daily deficit, expect to lose ~0.5 kg/week — reaching your -5 kg goal in ~{int(weeks)} weeks."
        color = "#10b981"
    elif "Muscle" in goal:
        weekly_change = 0.25
        target_change_kg = 5
        weeks = target_change_kg / weekly_change
        note  = f"At a 300 kcal daily surplus, expect to gain ~0.25 kg/week — adding 5 kg of lean mass in ~{int(weeks)} weeks."
        color = "#7c3aed"
    else:
        note  = "Maintenance calories keep your current body composition stable."
        color = "#06b6d4"

    st.markdown(f'<div class="info-banner" style="border-color:{color}55; color:{color}">📅 {note}</div>',
                unsafe_allow_html=True)


# ════════════════════════════════════════════════
#  TAB 5 — FOOD EXPLORER
# ════════════════════════════════════════════════
with t5:

    # ── Search + filters ──────────────────────────
    st.markdown('<div class="shdr">Browse Foods</div>', unsafe_allow_html=True)
    sc1, sc2, sc3 = st.columns([3, 1, 1])
    with sc1:
        query = st.text_input("Search foods…", placeholder="e.g. chicken, lentil, oat")
    with sc2:
        all_cats = ["All"] + sorted({f.category.capitalize() for f in st.session_state.foods})
        cat_f    = st.selectbox("Category", all_cats)
    with sc3:
        sort_by = st.selectbox("Sort by", ["Score","Calories","Protein","Fat"])

    foods_view = st.session_state.foods
    if query:       foods_view = [f for f in foods_view if query.lower() in f.name.lower()]
    if cat_f != "All": foods_view = [f for f in foods_view if f.category.capitalize() == cat_f]
    sort_key = {"Score": lambda f: f.nutrition_score(), "Calories": lambda f: f.calories,
                "Protein": lambda f: f.protein, "Fat": lambda f: f.fat}
    foods_view = sorted(foods_view, key=sort_key[sort_by], reverse=True)

    excl = st.session_state.excluded
    n_excl = len(excl)
    active = len([f for f in foods_view if f.id not in excl])
    st.markdown(
        f'<p style="color:#475569;font-size:.85rem;">'
        f'{len(foods_view)} foods shown &nbsp;·&nbsp; '
        f'<span style="color:#10b981">{active} active</span>'
        f'{"&nbsp;·&nbsp;<span style=color:#f87171>" + str(n_excl) + " excluded</span>" if n_excl else ""}'
        f'</p>', unsafe_allow_html=True)

    if not foods_view:
        st.info("No foods match your filters.")
    else:
        col_a, col_b = st.columns(2)
        for i, f in enumerate(foods_view):
            is_excl = f.id in excl
            (col_a if i % 2 == 0 else col_b).markdown(fcard(f, is_excl), unsafe_allow_html=True)

    # ── Exclusion manager ─────────────────────────
    st.markdown('<div class="shdr">Exclude Foods from Meal Plans</div>', unsafe_allow_html=True)
    st.markdown('<p style="color:#475569;font-size:.85rem;">Selected foods will be skipped when auto-generating a meal plan.</p>',
                unsafe_allow_html=True)

    all_names   = sorted(f.name for f in st.session_state.foods)
    excl_names  = sorted(f.name for f in st.session_state.foods if f.id in st.session_state.excluded)
    new_excl    = st.multiselect("Foods to exclude:", all_names, default=excl_names)
    name_to_id  = {f.name: f.id for f in st.session_state.foods}
    st.session_state.excluded = {name_to_id[n] for n in new_excl if n in name_to_id}

    # ── Add custom food ───────────────────────────
    st.markdown('<div class="shdr">Add a Custom Food</div>', unsafe_allow_html=True)
    with st.form("add_food_form", clear_on_submit=True):
        f1, f2 = st.columns([2, 1])
        with f1:
            new_name = st.text_input("Food name", placeholder="e.g. Homemade Protein Bar")
        with f2:
            new_cat  = st.selectbox("Category",
                ["protein","dairy","legume","carb","vegetable","fat","fruit","supplement","custom"])
        c1, c2, c3, c4 = st.columns(4)
        new_cal  = c1.number_input("Calories",    min_value=0, max_value=2000, value=0, step=1)
        new_pro  = c2.number_input("Protein (g)", min_value=0.0, max_value=200.0, value=0.0, step=0.1)
        new_carb = c3.number_input("Carbs (g)",   min_value=0.0, max_value=300.0, value=0.0, step=0.1)
        new_fat  = c4.number_input("Fat (g)",     min_value=0.0, max_value=200.0, value=0.0, step=0.1)
        submitted = st.form_submit_button("Add to Database", type="primary", use_container_width=True)
        if submitted:
            if not new_name.strip():
                st.error("Please enter a food name.")
            elif any(f.name.lower() == new_name.strip().lower() for f in st.session_state.foods):
                st.error(f'"{new_name.strip()}" already exists in the database.')
            else:
                st.session_state.foods.append(
                    FoodItem(new_name.strip(), new_cal, new_pro, new_carb, new_fat, new_cat)
                )
                st.success(f'"{new_name.strip()}" added successfully!')

    # Remove custom foods
    custom_foods = [f for f in st.session_state.foods if f.category == "custom"]
    if custom_foods:
        st.markdown('<div class="shdr">Your Custom Foods</div>', unsafe_allow_html=True)
        for cf in custom_foods:
            col_info, col_btn = st.columns([5, 1])
            col_info.markdown(fcard(cf, cf.id in st.session_state.excluded), unsafe_allow_html=True)
            if col_btn.button("Remove", key=f"del_{cf.id}"):
                st.session_state.foods = [f for f in st.session_state.foods if f.id != cf.id]
                st.session_state.excluded.discard(cf.id)
                st.rerun()

    # ── Radar inspector ───────────────────────────
    st.markdown('<div class="shdr">Nutritional Profile Radar</div>', unsafe_allow_html=True)
    food_names = [f.name for f in st.session_state.foods]
    sel_food   = st.selectbox("Select a food to inspect:", food_names)
    match      = next((f for f in st.session_state.foods if f.name == sel_food), None)
    if match:
        rc1, rc2 = st.columns([1, 1])
        with rc1:
            st.plotly_chart(chart_radar(match), use_container_width=True, key="exp_radar")
        with rc2:
            score = match.nutrition_score()
            sc    = "#10b981" if score >= 70 else ("#f59e0b" if score >= 40 else "#ef4444")
            st.markdown(f"""
            <div class="glass" style="padding:1.5rem;margin-top:1rem;">
              <div style="display:flex;align-items:center;gap:.8rem;margin-bottom:1.2rem;">
                <span style="font-size:2rem">{CAT_ICON.get(match.category,'🍽️')}</span>
                <div>
                  <div style="color:#e2e8f0;font-size:1.05rem;font-weight:700">{match.name}</div>
                  <div style="color:#64748b;font-size:.78rem">{match.category.capitalize()}</div>
                </div>
                <span style="margin-left:auto;background:{sc}22;border:1px solid {sc}55;color:{sc};
                             border-radius:99px;padding:4px 14px;font-weight:800;font-size:.9rem">
                  {score} / 100
                </span>
              </div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:.8rem;">
                <div style="background:rgba(255,255,255,.04);border-radius:10px;padding:.8rem;text-align:center">
                  <div style="color:#fbbf24;font-size:1.4rem;font-weight:800">{match.calories}</div>
                  <div style="color:#64748b;font-size:.7rem;font-weight:700">CALORIES</div>
                </div>
                <div style="background:rgba(255,255,255,.04);border-radius:10px;padding:.8rem;text-align:center">
                  <div style="color:#34d399;font-size:1.4rem;font-weight:800">{match.protein}g</div>
                  <div style="color:#64748b;font-size:.7rem;font-weight:700">PROTEIN</div>
                </div>
                <div style="background:rgba(255,255,255,.04);border-radius:10px;padding:.8rem;text-align:center">
                  <div style="color:#60a5fa;font-size:1.4rem;font-weight:800">{match.carbs}g</div>
                  <div style="color:#64748b;font-size:.7rem;font-weight:700">CARBS</div>
                </div>
                <div style="background:rgba(255,255,255,.04);border-radius:10px;padding:.8rem;text-align:center">
                  <div style="color:#f472b6;font-size:1.4rem;font-weight:800">{match.fat}g</div>
                  <div style="color:#64748b;font-size:.7rem;font-weight:700">FAT</div>
                </div>
              </div>
              <div style="margin-top:1rem;background:rgba(124,58,237,.08);border:1px solid rgba(124,58,237,.2);
                          border-radius:10px;padding:.8rem;text-align:center">
                <div style="color:#a78bfa;font-size:1.2rem;font-weight:800">{match.protein_density()}</div>
                <div style="color:#64748b;font-size:.7rem;font-weight:700">PROTEIN PER CALORIE</div>
              </div>
            </div>""", unsafe_allow_html=True)

    # ── Full database table ───────────────────────
    st.markdown('<div class="shdr">Full Database</div>', unsafe_allow_html=True)
    all_df = pd.DataFrame([{
        "Food":        f.name,
        "Category":    f.category.capitalize(),
        "Excluded":    "Yes" if f.id in st.session_state.excluded else "",
        "Cal":         f.calories,
        "Protein (g)": f.protein,
        "Carbs (g)":   f.carbs,
        "Fat (g)":     f.fat,
        "Density":     f.protein_density(),
        "Score":       f.nutrition_score(),
    } for f in sorted(st.session_state.foods, key=lambda f: f.nutrition_score(), reverse=True)])
    st.dataframe(
        all_df.style
              .bar(subset=["Score"],       color="#7c3aed", vmin=0, vmax=100)
              .bar(subset=["Protein (g)"], color="#10b981", vmin=0)
              .format({"Density":"{:.3f}", "Score":"{:.1f}",
                       "Protein (g)":"{:.1f}", "Carbs (g)":"{:.1f}", "Fat (g)":"{:.1f}"}),
        use_container_width=True, hide_index=True,
    )


# ══════════════════════════════════════════════════════════
#  FOOTER
# ══════════════════════════════════════════════════════════
st.markdown("""
<div style="text-align:center; color:#1e293b; padding:2.5rem 0 1rem; font-size:.8rem; margin-top:2rem;
            border-top:1px solid rgba(255,255,255,.05);">
  🥗 <span style="color:#475569; font-weight:700">NutriFit AI</span>
  <span style="color:#1e293b"> &nbsp;·&nbsp; </span>
  <span style="color:#334155">Data Engineer &bull; AI Engineer &bull; Optimization &bull; Visualization</span>
  <br><span style="color:#1e293b; margin-top:.4rem; display:block">Built with Streamlit · Plotly · Python</span>
</div>
""", unsafe_allow_html=True)
