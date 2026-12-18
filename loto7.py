import streamlit as st
import streamlit.components.v1 as components
import random
import re
import requests
from html.parser import HTMLParser
from collections import Counter

CAT_LEFT = (
    '<svg width="60" height="56" viewBox="0 0 80 72" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<g stroke="#d4af37" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" fill="none">'
    '<polygon points="14,32 8,8 28,24"/>'
    '<polygon points="56,32 62,8 44,24"/>'
    '<ellipse cx="35" cy="46" rx="26" ry="24"/>'
    '<circle cx="27" cy="40" r="3.5"/>'
    '<path d="M43 40 Q47 38 51 40"/>'
    '<ellipse cx="35" cy="48" rx="3" ry="2"/>'
    '<path d="M30 53 Q35 59 40 53"/>'
    '<line x1="38" y1="49" x2="53" y2="46"/>'
    '<line x1="38" y1="51" x2="53" y2="53"/>'
    '<line x1="32" y1="49" x2="17" y2="46"/>'
    '<line x1="32" y1="51" x2="17" y2="53"/>'
    '</g></svg>'
)

CAT_RIGHT = (
    '<svg width="60" height="56" viewBox="0 0 80 72" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<g stroke="#d4af37" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" fill="none">'
    '<polygon points="20,32 14,8 32,24"/>'
    '<polygon points="60,32 66,8 48,24"/>'
    '<ellipse cx="40" cy="46" rx="26" ry="24"/>'
    '<path d="M28 40 Q32 37 36 40"/>'
    '<path d="M44 40 Q48 37 52 40"/>'
    '<ellipse cx="40" cy="48" rx="3" ry="2"/>'
    '<path d="M35 53 Q40 59 45 53"/>'
    '<line x1="43" y1="49" x2="58" y2="46"/>'
    '<line x1="43" y1="51" x2="58" y2="53"/>'
    '<line x1="37" y1="49" x2="22" y2="46"/>'
    '<line x1="37" y1="51" x2="22" y2="53"/>'
    '</g></svg>'
)

st.set_page_config(page_title="LOTO 7", page_icon="🃏", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Oswald:wght@400;600&display=swap');

html, body, [class*="css"] {
    background-color: #0a0f0a !important;
    color: #f0e6c8 !important;
    font-family: 'Oswald', sans-serif;
}
.stApp {
    background: radial-gradient(ellipse at 50% 0%, #132013 0%, #0a0f0a 55%) !important;
}
.block-container {
    padding-top: 0.5rem !important;
    padding-bottom: 1rem !important;
    padding-left: 0.8rem !important;
    padding-right: 0.8rem !important;
}
header[data-testid="stHeader"] { height: 0 !important; min-height: 0 !important; }

.title-area {
    text-align: center;
    padding: 0 0 0.8rem;
    border-bottom: 1.5px solid #d4af37;
    margin-bottom: 0.8rem;
}
.cat-header {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
}
.title-area h1 {
    font-family: 'Playfair Display', serif;
    color: #d4af37;
    font-size: clamp(1.6rem, 7vw, 3rem);
    letter-spacing: 0.15em;
    text-shadow: 0 0 18px rgba(212,175,55,0.35);
    margin: 0.3rem 0 0.1rem;
    line-height: 1;
    white-space: nowrap;
}
.title-area p {
    color: #7a6530;
    font-size: clamp(0.5rem, 2vw, 0.78rem);
    letter-spacing: 0.2em;
    margin: 0.2rem 0 0;
    white-space: nowrap;
}

.stTabs [data-baseweb="tab-list"] {
    justify-content: center;
    gap: 12px;
    border-bottom: 1px solid #2a2a1a;
}
.stTabs [data-baseweb="tab"] {
    color: #8a7a50 !important;
    font-family: 'Oswald', sans-serif !important;
    letter-spacing: 0.1em;
    background-color: transparent !important;
}
.stTabs [aria-selected="true"] {
    color: #d4af37 !important;
    border-bottom-color: #d4af37 !important;
}

.status-bar {
    text-align: center;
    padding: 0.3rem;
    font-size: clamp(0.75rem, 3vw, 0.95rem);
    letter-spacing: 0.06em;
    margin: 0 0 0.3rem;
}
.status-ok   { color: #5dbf70; }
.status-warn { color: #d4af37; }
.status-err  { color: #c05050; }

.divider-gold {
    border: none;
    height: 1px;
    background: linear-gradient(to right, transparent, #d4af37, transparent);
    margin: 0.8rem 0;
}

div[data-testid="stCheckbox"] {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: clamp(36px, 11vw, 52px) !important;
    height: clamp(36px, 11vw, 52px) !important;
    border-radius: 50% !important;
    background: #141a14 !important;
    border: 2px solid #2a2a1a !important;
    margin: 2px auto !important;
    cursor: pointer !important;
    transition: all 0.15s ease !important;
    padding: 0 !important;
}
div[data-testid="stCheckbox"]:hover { border-color: #665520 !important; }
div[data-testid="stCheckbox"]:has(input:checked) {
    background: radial-gradient(circle at 38% 35%, #f0c845, #c8920a) !important;
    border-color: #e8c040 !important;
    box-shadow: 0 0 8px rgba(212,175,55,0.5) !important;
}
div[data-testid="stCheckbox"] label {
    font-family: 'Playfair Display', serif !important;
    font-size: clamp(0.65rem, 2.5vw, 1rem) !important;
    font-weight: 700 !important;
    color: #4a4a3a !important;
    cursor: pointer !important;
    padding: 0 !important;
    margin: 0 !important;
    width: 100% !important;
    text-align: center !important;
    line-height: 1 !important;
}
div[data-testid="stCheckbox"]:has(input:checked) label { color: #1a0800 !important; }
div[data-testid="stCheckbox"] label p { margin: 0 !important; text-align: center !important; }
div[data-testid="stCheckbox"] svg { display: none !important; }
div[data-testid="stCheckbox"] input[type="checkbox"] {
    position: absolute !important;
    width: clamp(36px, 11vw, 52px) !important;
    height: clamp(36px, 11vw, 52px) !important;
    opacity: 0 !important;
    cursor: pointer !important;
    margin: 0 !important;
}

[data-testid="column"] { padding-left: 2px !important; padding-right: 2px !important; }

.ctrl-btn .stButton > button {
    background: transparent !important;
    border: 1px solid #3a3a2a !important;
    color: #8a7a50 !important;
    font-size: 0.82rem !important;
    padding: 0.3rem 1rem !important;
    letter-spacing: 0.08em !important;
    box-shadow: none !important;
}
.ctrl-btn .stButton > button:hover {
    border-color: #d4af37 !important;
    color: #d4af37 !important;
}

.draw-btn-inline .stButton > button {
    background: linear-gradient(135deg, #b8860b 0%, #e8c84a 50%, #b8860b 100%) !important;
    color: #0a0800 !important;
    font-family: 'Playfair Display', serif !important;
    font-size: clamp(0.5rem, 1.8vw, 0.8rem) !important;
    font-weight: 900 !important;
    border: none !important;
    border-radius: 8px !important;
    height: clamp(36px, 11vw, 52px) !important;
    box-shadow: 0 3px 14px rgba(212,175,55,0.35) !important;
    transition: all 0.18s !important;
    padding: 2px !important;
    line-height: 1.2 !important;
    white-space: normal !important;
}
.draw-btn-inline .stButton > button:hover:not(:disabled) {
    transform: translateY(-2px) !important;
    box-shadow: 0 7px 22px rgba(212,175,55,0.55) !important;
}
.draw-btn-inline .stButton > button:disabled {
    background: #1a1a1a !important;
    color: #3a3a3a !important;
    box-shadow: none !important;
}

.result-wrapper {
    background: #0d120d;
    border: 1px solid #222;
    border-radius: 14px;
    padding: 1.2rem 0.8rem;
    text-align: center;
    margin-top: 0.8rem;
}
.result-title {
    font-family: 'Playfair Display', serif;
    color: #d4af37;
    font-size: clamp(0.85rem, 4vw, 1.4rem);
    letter-spacing: 0.15em;
    margin-bottom: 0.8rem;
}
.result-balls { display: flex; justify-content: center; flex-wrap: wrap; gap: 6px; }
.result-ball {
    width: clamp(36px, 10vw, 66px);
    height: clamp(36px, 10vw, 66px);
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: 'Playfair Display', serif;
    font-size: clamp(0.75rem, 3vw, 1.4rem);
    font-weight: 900;
    box-shadow: 0 5px 18px rgba(0,0,0,0.6);
}

.rank-podium { display: flex; justify-content: center; gap: 10px; margin: 1rem 0; }
.podium-card {
    flex: 1;
    background: #111811;
    border: 1px solid #3a3a2a;
    border-radius: 12px;
    padding: 0.8rem 0.4rem;
    text-align: center;
}
.podium-card.rank-1 { border-color: #d4af37; box-shadow: 0 0 15px rgba(212,175,55,0.25); }
.podium-label { font-size: 0.78rem; color: #d4af37; letter-spacing: 0.1em; margin-bottom: 0.3rem; }
.podium-num { font-family: 'Playfair Display', serif; font-size: 2rem; font-weight: 900; color: #f0e6c8; line-height: 1.1; }
.podium-pct { font-size: 0.85rem; color: #5dbf70; margin-top: 0.2rem; }
.rank-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #0e140e;
    border: 1px solid #1f261f;
    border-radius: 8px;
    padding: 0.5rem 0.9rem;
    margin-bottom: 6px;
}
.rank-badge { font