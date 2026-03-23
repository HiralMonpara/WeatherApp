import streamlit as st
import requests
from datetime import datetime, timedelta
from gtts import gTTS
import os, base64, tempfile

# ── CONFIG ────────────────────────────────────────────────────────────────────
API_KEY  = "ae70594ffb748439fa5f2eaa80a3fbc2"
BASE_URL = "https://api.openweathermap.org/data/2.5"

# ── WORLD CITIES BY CONTINENT ─────────────────────────────────────────────────
WORLD_CITIES = {
    "🌏 Asia": [
        "Mumbai","Delhi","Ahmedabad","Bangalore","Chennai","Kolkata","Hyderabad","Pune","Jaipur","Surat",
        "Tokyo","Osaka","Kyoto","Hiroshima","Sapporo","Beijing","Shanghai","Shenzhen","Guangzhou","Chengdu",
        "Seoul","Busan","Bangkok","Singapore","Kuala Lumpur","Jakarta","Manila","Hanoi","Ho Chi Minh City",
        "Karachi","Lahore","Dhaka","Colombo","Kathmandu","Kabul","Tehran","Baghdad","Riyadh","Dubai",
        "Abu Dhabi","Doha","Kuwait City","Muscat","Amman","Beirut","Tel Aviv","Jerusalem","Istanbul",
        "Tashkent","Almaty","Baku","Yerevan","Tbilisi","Ulaanbaatar","Yangon","Phnom Penh","Vientiane",
    ],
    "🌍 Africa": [
        "Cairo","Alexandria","Lagos","Abuja","Nairobi","Johannesburg","Cape Town","Durban","Casablanca",
        "Tunis","Algiers","Accra","Dakar","Addis Ababa","Dar es Salaam","Khartoum","Kampala","Lusaka",
        "Harare","Maputo","Antananarivo","Luanda","Douala","Kinshasa","Abidjan","Bamako","Ouagadougou",
        "Niamey","Conakry","Freetown","Monrovia","Tripoli","Mogadishu","Djibouti",
    ],
    "🌎 Americas": [
        "New York","Los Angeles","Chicago","Houston","Phoenix","Philadelphia","San Antonio","San Diego",
        "Dallas","San Jose","Austin","Jacksonville","Seattle","Denver","Boston","Nashville","Portland",
        "Las Vegas","Memphis","Atlanta","Miami","Minneapolis","New Orleans","Cleveland","Tampa",
        "Toronto","Vancouver","Montreal","Calgary","Ottawa","Edmonton","Winnipeg",
        "Mexico City","Guadalajara","Monterrey","Cancun","Puebla",
        "São Paulo","Rio de Janeiro","Brasilia","Salvador","Fortaleza","Curitiba","Manaus","Recife",
        "Buenos Aires","Bogota","Lima","Santiago","Caracas","Quito","La Paz","Asuncion","Montevideo",
        "Panama City","San Jose","Guatemala City","Havana","Kingston","Port-au-Prince","Santo Domingo",
    ],
    "🌍 Europe": [
        "London","Paris","Berlin","Madrid","Rome","Vienna","Prague","Amsterdam","Brussels","Warsaw",
        "Budapest","Bucharest","Munich","Hamburg","Frankfurt","Stockholm","Oslo","Copenhagen","Helsinki",
        "Zurich","Geneva","Lisbon","Athens","Dublin","Edinburgh","Barcelona","Seville","Valencia",
        "Milan","Naples","Turin","Krakow","Gdansk","Lyon","Marseille","Toulouse","Nice","Bordeaux",
        "Rotterdam","The Hague","Antwerp","Ghent","Sofia","Zagreb","Ljubljana","Bratislava","Tallinn",
        "Riga","Vilnius","Minsk","Kyiv","Chisinau","Skopje","Tirana","Pristina","Sarajevo","Belgrade",
        "Moscow","Saint Petersburg","Novosibirsk","Yekaterinburg","Kazan",
    ],
    "🌏 Oceania": [
        "Sydney","Melbourne","Brisbane","Perth","Adelaide","Gold Coast","Newcastle","Canberra","Hobart",
        "Auckland","Wellington","Christchurch","Hamilton","Tauranga","Dunedin",
        "Suva","Noumea","Port Moresby","Honiara","Port Vila","Nuku'alofa","Apia","Papeete",
    ],
}

# ── LANGUAGES ─────────────────────────────────────────────────────────────────
LANGUAGES = {
    "🇬🇧 English":    {"code": "en",    "gtts": "en",    "label": "English"},
    "🇮🇳 Hindi":      {"code": "hi",    "gtts": "hi",    "label": "हिन्दी"},
    "🇮🇳 Gujarati":   {"code": "gu",    "gtts": "gu",    "label": "ગુજરાતી"},
    "🇪🇸 Spanish":    {"code": "es",    "gtts": "es",    "label": "Español"},
    "🇫🇷 French":     {"code": "fr",    "gtts": "fr",    "label": "Français"},
    "🇩🇪 German":     {"code": "de",    "gtts": "de",    "label": "Deutsch"},
    "🇯🇵 Japanese":   {"code": "ja",    "gtts": "ja",    "label": "日本語"},
    "🇨🇳 Chinese":    {"code": "zh-cn", "gtts": "zh-CN", "label": "中文"},
    "🇦🇪 Arabic":     {"code": "ar",    "gtts": "ar",    "label": "العربية"},
    "🇵🇹 Portuguese": {"code": "pt",    "gtts": "pt",    "label": "Português"},
    "🇷🇺 Russian":    {"code": "ru",    "gtts": "ru",    "label": "Русский"},
    "🇰🇷 Korean":     {"code": "ko",    "gtts": "ko",    "label": "한국어"},
    "🇮🇹 Italian":    {"code": "it",    "gtts": "it",    "label": "Italiano"},
    "🇹🇷 Turkish":    {"code": "tr",    "gtts": "tr",    "label": "Türkçe"},
    "🇸🇦 Urdu":       {"code": "ur",    "gtts": "ur",    "label": "اردو"},
}

SPEECH_TEMPLATES = {
    "en": "The weather in {city} is {desc}. Temperature {temp}°C, feels like {feels}°C. Humidity {humidity}%. Wind {wind} metres per second.",
    "hi": "{city} में मौसम {desc} है। तापमान {temp}°C, महसूस होता है {feels}°C। आर्द्रता {humidity}%। हवा {wind} मी/से।",
    "gu": "{city}માં {desc} હવામાન છે। તાપ {temp}°C, અનુભવ {feels}°C. ભેજ {humidity}%, પવન {wind} મી/સે.",
    "es": "En {city} el tiempo es {desc}. Temperatura {temp}°C, sensación {feels}°C. Humedad {humidity}%. Viento {wind} m/s.",
    "fr": "À {city} le temps est {desc}. Température {temp}°C, ressenti {feels}°C. Humidité {humidity}%. Vent {wind} m/s.",
    "de": "In {city} ist es {desc}. Temperatur {temp}°C, gefühlt {feels}°C. Luftfeuchtigkeit {humidity}%. Wind {wind} m/s.",
    "ja": "{city}の天気は{desc}です。気温{temp}度、体感{feels}度。湿度{humidity}%、風速{wind}m/s。",
    "zh-cn": "{city}天气{desc}，温度{temp}度，体感{feels}度，湿度{humidity}%，风速{wind}米每秒。",
    "ar": "طقس {city} {desc}، درجة الحرارة {temp}، تشعر بـ{feels}، رطوبة {humidity}%، رياح {wind} م/ث.",
    "pt": "Em {city} o tempo é {desc}. Temperatura {temp}°C, sensação {feels}°C. Humidade {humidity}%. Vento {wind} m/s.",
    "ru": "В {city} погода {desc}. Температура {temp}°C, ощущается как {feels}°C. Влажность {humidity}%. Ветер {wind} м/с.",
    "ko": "{city}의 날씨는 {desc}입니다. 기온 {temp}도, 체감 {feels}도. 습도 {humidity}%. 풍속 {wind}m/s.",
    "it": "A {city} il tempo è {desc}. Temperatura {temp}°C, percepita {feels}°C. Umidità {humidity}%. Vento {wind} m/s.",
    "tr": "{city}'de hava {desc}. Sıcaklık {temp}°C, hissedilen {feels}°C. Nem %{humidity}. Rüzgar {wind} m/s.",
    "ur": "{city} میں موسم {desc} ہے۔ درجہ حرارت {temp}°C، محسوس {feels}°C۔ نمی {humidity}%۔ ہوا {wind} م/س۔",
}

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="🌤️ WeatherSphere",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── RESPONSIVE CSS ────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* ─── BASE ─────────────────────────────────────────────────── */
html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif !important; }

.stApp {
    background: #070b14 !important;
    background-image:
        radial-gradient(ellipse 80% 50% at 50% -20%, rgba(99,102,241,0.25) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 80%, rgba(14,165,233,0.12) 0%, transparent 50%) !important;
    min-height: 100vh;
}

/* ─── HIDE STREAMLIT CHROME ─────────────────────────────────── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1rem 1.5rem 3rem 1.5rem !important; max-width: 1400px !important; }

/* ─── SIDEBAR — DESKTOP: always visible ─────────────────────── */
@media (min-width: 768px) {
    [data-testid="stSidebar"] {
        transform: translateX(0) !important;
        min-width: 260px !important;
        max-width: 280px !important;
        visibility: visible !important;
    }
    /* hide the collapse arrow on desktop */
    [data-testid="collapsedControl"],
    [data-testid="stSidebarCollapsedControl"] {
        display: none !important;
    }
}

/* ─── SIDEBAR — MOBILE: collapsible, proper width ────────────── */
@media (max-width: 767px) {
    [data-testid="stSidebar"] {
        min-width: 80vw !important;
        max-width: 85vw !important;
    }
    /* show collapse arrow on mobile so user can close it */
    [data-testid="collapsedControl"],
    [data-testid="stSidebarCollapsedControl"] {
        display: flex !important;
        visibility: visible !important;
    }
}

/* ─── SIDEBAR — SHARED STYLES ────────────────────────────────── */
[data-testid="stSidebar"] {
    background: #0c1120 !important;
    border-right: 1px solid rgba(99,102,241,0.2) !important;
}
[data-testid="stSidebar"] * { color: #cbd5e1 !important; }
[data-testid="stSidebarContent"] { padding: 1.2rem 1rem !important; }

/* ─── HEADER ────────────────────────────────────────────────── */
.ws-header {
    text-align: center;
    padding: 1.4rem 1rem 0.8rem;
    margin-bottom: 1rem;
}
.ws-logo {
    font-size: clamp(2rem, 6vw, 3.4rem);
    font-weight: 800;
    background: linear-gradient(135deg, #818cf8 0%, #38bdf8 50%, #34d399 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -1.5px;
    line-height: 1;
}
.ws-tagline {
    font-size: clamp(0.75rem, 2vw, 0.9rem);
    color: #475569;
    margin-top: 0.3rem;
    letter-spacing: 0.5px;
}

/* ─── SEARCH BAR ────────────────────────────────────────────── */
.search-wrap {
    display: flex;
    gap: 0.6rem;
    align-items: stretch;
    margin-bottom: 1rem;
}
/* Force dark input on all Streamlit versions */
[data-testid="stTextInput"] input,
[data-testid="stTextInput"] > div > div > input,
div[data-baseweb="input"] input,
div[data-baseweb="base-input"] input {
    background: #0d1117 !important;
    background-color: #0d1117 !important;
    border: 1.5px solid rgba(99,102,241,0.45) !important;
    border-radius: 14px !important;
    color: #f1f5f9 !important;
    -webkit-text-fill-color: #f1f5f9 !important;
    font-size: 1rem !important;
    padding: 0.7rem 1rem !important;
    height: 48px !important;
    transition: border-color 0.2s !important;
    caret-color: #818cf8 !important;
}
[data-testid="stTextInput"] input:focus,
div[data-baseweb="input"]:focus-within input {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.25) !important;
    background: #0d1117 !important;
}
/* Wrapper backgrounds */
[data-testid="stTextInput"] > div,
[data-testid="stTextInput"] > div > div,
div[data-baseweb="input"],
div[data-baseweb="base-input"] {
    background: #0d1117 !important;
    background-color: #0d1117 !important;
    border-radius: 14px !important;
    border: none !important;
}
[data-testid="stTextInput"] input::placeholder { color: #475569 !important; opacity: 1 !important; }
[data-testid="stTextInput"] label { display: none !important; }

/* ─── BUTTONS ───────────────────────────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, #4f46e5, #0ea5e9) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 14px !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    padding: 0.6rem 1.2rem !important;
    height: 48px !important;
    transition: all 0.25s !important;
    white-space: nowrap !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(79,70,229,0.45) !important;
    opacity: 0.95 !important;
}
.speak-btn .stButton > button {
    background: linear-gradient(135deg, #059669, #0284c7) !important;
    width: 100% !important;
    font-size: 0.9rem !important;
}

/* ─── GLASS CARD ────────────────────────────────────────────── */
.g-card {
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 20px;
    padding: 1.4rem;
    margin-bottom: 1rem;
}

/* ─── MAIN WEATHER ──────────────────────────────────────────── */
.main-emoji    { font-size: clamp(3rem,8vw,5rem); text-align:center; line-height:1; margin-bottom:0.3rem; }
.main-city     { font-size: clamp(1.4rem,4vw,2rem); font-weight:800; color:#38bdf8; text-align:center; }
.main-country  { font-size:0.82rem; color:#475569; text-align:center; margin-bottom:0.8rem; }
.main-temp     { font-size: clamp(3.5rem,10vw,5.5rem); font-weight:800; color:#f8fafc; text-align:center; line-height:1; }
.main-desc     { font-size:1.2rem; color:#a78bfa; text-align:center; text-transform:capitalize; font-weight:600; }
.main-hl {
    display:flex; justify-content:center; gap:1.2rem;
    font-size:0.88rem; color:#64748b; margin-top:0.5rem; flex-wrap:wrap;
}
.main-hl span  { white-space:nowrap; }

/* ─── METRIC GRID ───────────────────────────────────────────── */
.met-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.6rem;
    margin-bottom: 0.8rem;
}
.met-item {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 0.8rem 0.4rem;
    text-align: center;
}
.met-ico   { font-size:1.4rem; line-height:1; }
.met-val   { font-size:1.1rem; font-weight:700; color:#f1f5f9; margin-top:0.2rem; font-family:'Space Grotesk',monospace; }
.met-lbl   { font-size:0.68rem; color:#64748b; text-transform:uppercase; letter-spacing:0.8px; margin-top:0.1rem; }

/* ─── PROGRESS ──────────────────────────────────────────────── */
.prog-wrap  { margin: 0.5rem 0; }
.prog-head  { display:flex; justify-content:space-between; font-size:0.8rem; color:#64748b; margin-bottom:4px; }
.prog-track { background:rgba(255,255,255,0.08); border-radius:8px; height:7px; overflow:hidden; }
.prog-fill  { height:100%; border-radius:8px; background:linear-gradient(90deg,#6366f1,#38bdf8); }

/* ─── SUN ROW ────────────────────────────────────────────────── */
.sun-row    { display:flex; justify-content:space-around; margin-top:0.8rem; }
.sun-box    { text-align:center; }
.sun-ico    { font-size:1.6rem; }
.sun-time   { font-weight:700; color:#fbbf24; font-size:0.95rem; }
.sun-lbl    { font-size:0.7rem; color:#64748b; text-transform:uppercase; letter-spacing:0.8px; }

/* ─── SECTION TITLE ─────────────────────────────────────────── */
.sec-title {
    font-size:0.78rem; font-weight:700; color:#64748b;
    text-transform:uppercase; letter-spacing:2px;
    border-left:3px solid #6366f1; padding-left:0.7rem;
    margin:1.2rem 0 0.7rem;
}

/* ─── FORECAST CARDS ────────────────────────────────────────── */
.fc-grid {
    display: grid;
    grid-template-columns: repeat(5,1fr);
    gap: 0.5rem;
}
.fc-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 0.8rem 0.4rem;
    text-align: center;
}
.fc-day    { font-size:0.72rem; font-weight:700; color:#94a3b8; text-transform:uppercase; letter-spacing:0.8px; }
.fc-date   { font-size:0.68rem; color:#334155; margin-bottom:0.3rem; }
.fc-ico    { font-size:1.8rem; line-height:1; margin:0.2rem 0; }
.fc-avg    { font-size:1.05rem; font-weight:700; color:#f1f5f9; font-family:'Space Grotesk',monospace; }
.fc-range  { font-size:0.72rem; margin-top:0.2rem; }
.fc-desc   { font-size:0.68rem; color:#475569; margin-top:0.2rem; }

/* ─── HOURLY ────────────────────────────────────────────────── */
.hr-grid {
    display: grid;
    grid-template-columns: repeat(8,1fr);
    gap: 0.4rem;
}
.hr-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 12px;
    padding: 0.5rem 0.2rem;
    text-align: center;
}
.hr-time  { font-size:0.65rem; font-weight:600; color:#64748b; }
.hr-ico   { font-size:1.3rem; line-height:1.2; }
.hr-temp  { font-size:0.85rem; font-weight:700; color:#f1f5f9; font-family:'Space Grotesk',monospace; }
.hr-pop   { font-size:0.62rem; color:#38bdf8; }

/* ─── AQI ───────────────────────────────────────────────────── */
.aqi-row { display:flex; align-items:center; gap:0.8rem; flex-wrap:wrap; margin-top:0.8rem; }
.aqi-badge {
    padding: 0.3rem 1rem;
    border-radius: 30px;
    font-weight: 700;
    font-size: 0.85rem;
    display: inline-block;
}
.aqi-1 { background:rgba(52,211,153,.18); color:#34d399; border:1px solid #34d399; }
.aqi-2 { background:rgba(250,204,21,.18); color:#facc15; border:1px solid #facc15; }
.aqi-3 { background:rgba(251,146,60,.18); color:#fb923c; border:1px solid #fb923c; }
.aqi-4 { background:rgba(239,68,68,.18);  color:#ef4444; border:1px solid #ef4444; }
.aqi-5 { background:rgba(168,85,247,.18); color:#a855f7; border:1px solid #a855f7; }
.aqi-detail { font-size:0.75rem; color:#64748b; }
.aqi-detail b { color:#94a3b8; }

/* ─── INFO LIST ─────────────────────────────────────────────── */
.info-row {
    display:flex; justify-content:space-between; align-items:center;
    padding: 0.5rem 0;
    border-bottom: 1px solid rgba(255,255,255,0.05);
    font-size: 0.85rem;
}
.info-row:last-child { border-bottom: none; }
.info-key { color:#64748b; }
.info-val { color:#f1f5f9; font-weight:600; font-family:'Space Grotesk',monospace; }

/* ─── SIDEBAR CITY BUTTONS — wrap & fit ─────────────────────── */
[data-testid="stSidebar"] .stButton > button {
    background: rgba(99,102,241,0.15) !important;
    border: 1px solid rgba(99,102,241,0.3) !important;
    border-radius: 10px !important;
    color: #a5b4fc !important;
    font-size: 0.76rem !important;
    font-weight: 600 !important;
    padding: 0.35rem 0.5rem !important;
    height: auto !important;
    min-height: 34px !important;
    white-space: normal !important;
    word-break: break-word !important;
    line-height: 1.3 !important;
    width: 100% !important;
    text-align: center !important;
    box-shadow: none !important;
    transition: background 0.2s !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(99,102,241,0.3) !important;
    color: #c7d2fe !important;
    transform: none !important;
    box-shadow: none !important;
}

/* ─── WELCOME ───────────────────────────────────────────────── */
.welcome {
    text-align:center;
    padding: 3rem 1rem 4rem;
}
.welcome-ico  { font-size:5rem; margin-bottom:1rem; }
.welcome-h    { font-size:clamp(1.1rem,3vw,1.5rem); font-weight:700; color:#94a3b8; }
.welcome-sub  { font-size:0.88rem; color:#334155; margin-top:0.5rem; }
.feature-grid {
    display:grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap:0.8rem;
    margin-top:2rem;
    max-width:800px;
    margin-left:auto;
    margin-right:auto;
}
.feat-item {
    background:rgba(255,255,255,0.03);
    border:1px solid rgba(255,255,255,0.07);
    border-radius:14px;
    padding:1rem;
    text-align:center;
}
.feat-ico  { font-size:1.8rem; }
.feat-lbl  { font-size:0.78rem; color:#64748b; margin-top:0.4rem; }

/* ─── SELECTBOX / RADIO ─────────────────────────────────────── */
[data-testid="stSelectbox"] > div > div {
    background: rgba(255,255,255,0.06) !important;
    border: 1.5px solid rgba(99,102,241,0.3) !important;
    border-radius: 12px !important;
    color: #f1f5f9 !important;
}
.stRadio label { color: #94a3b8 !important; font-size: 0.85rem !important; }
.stRadio [data-testid="stWidgetLabel"] { color: #64748b !important; font-size: 0.75rem !important; }

/* ─── RESPONSIVE: TABLET ────────────────────────────────────── */
@media (max-width: 900px) {
    .fc-grid { grid-template-columns: repeat(5,1fr) !important; }
    .hr-grid { grid-template-columns: repeat(4,1fr) !important; }
    .met-grid { grid-template-columns: repeat(3,1fr) !important; }
    .block-container { padding: 0.8rem 0.8rem 2rem !important; }
}

/* ─── RESPONSIVE: MOBILE ────────────────────────────────────── */
@media (max-width: 640px) {
    .fc-grid { grid-template-columns: repeat(3,1fr) !important; }
    .hr-grid { grid-template-columns: repeat(4,1fr) !important; }
    .met-grid { grid-template-columns: repeat(2,1fr) !important; }
    .met-val { font-size:0.95rem !important; }
    .main-temp { font-size:3.2rem !important; }
    .main-city { font-size:1.3rem !important; }
    .g-card { padding:1rem !important; }
    .block-container { padding: 0.5rem 0.5rem 2rem !important; }
    .qc-grid { grid-template-columns: 1fr 1fr 1fr !important; }
    .sun-row { gap:0.5rem !important; }
    .hr-card { padding:0.4rem 0.1rem !important; }
}

/* ─── SCROLLBAR ─────────────────────────────────────────────── */
::-webkit-scrollbar { width:5px; }
::-webkit-scrollbar-track { background:transparent; }
::-webkit-scrollbar-thumb { background:rgba(99,102,241,0.4); border-radius:10px; }
</style>
""", unsafe_allow_html=True)


# ── HELPERS ───────────────────────────────────────────────────────────────────
def wx_emoji(cond):
    c = cond.lower()
    if "thunder" in c: return "⛈️"
    if "drizzle" in c: return "🌦️"
    if "rain"    in c: return "🌧️"
    if "snow"    in c: return "❄️"
    if "mist"    in c or "fog" in c or "haze" in c: return "🌫️"
    if "clear"   in c: return "☀️"
    if "cloud"   in c: return "⛅"
    return "🌤️"

def wind_dir(deg):
    d = ["N","NE","E","SE","S","SW","W","NW"]
    return d[int((deg+22.5)/45)%8]

def aqi_info(n):
    return [
        None,
        ("Good",      "aqi-1", "😊"),
        ("Fair",      "aqi-2", "🙂"),
        ("Moderate",  "aqi-3", "😐"),
        ("Poor",      "aqi-4", "😷"),
        ("Very Poor", "aqi-5", "🤢"),
    ][n]

def uv_label(u):
    if u < 3:  return "🟢 Low"
    if u < 6:  return "🟡 Moderate"
    if u < 8:  return "🟠 High"
    if u < 11: return "🔴 Very High"
    return "☢️ Extreme"

@st.cache_data(ttl=300, show_spinner=False)
def get_weather(city, units):
    try:
        r = requests.get(f"{BASE_URL}/weather",
                         params={"q": city,"appid": API_KEY,"units": units}, timeout=8)
        return (r.json(), None) if r.ok else (None, r.json().get("message","City not found"))
    except Exception as e:
        return None, str(e)

@st.cache_data(ttl=300, show_spinner=False)
def get_forecast(city, units):
    try:
        r = requests.get(f"{BASE_URL}/forecast",
                         params={"q": city,"appid": API_KEY,"units": units,"cnt":40}, timeout=8)
        return r.json() if r.ok else None
    except:
        return None

@st.cache_data(ttl=300, show_spinner=False)
def get_air(lat, lon):
    try:
        r = requests.get("http://api.openweathermap.org/data/2.5/air_pollution",
                         params={"lat":lat,"lon":lon,"appid":API_KEY}, timeout=8)
        return r.json() if r.ok else None
    except:
        return None

def tts_play(text, lang):
    try:
        tts = gTTS(text=text, lang=lang, slow=False)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
            tts.save(f.name)
            return f.name
    except Exception as e:
        st.error(f"TTS error: {e}")
        return None

def autoplay(fp):
    with open(fp,"rb") as f: data = f.read()
    b64 = base64.b64encode(data).decode()
    st.markdown(f'<audio autoplay style="display:none"><source src="data:audio/mp3;base64,{b64}" type="audio/mp3"></audio>',
                unsafe_allow_html=True)
    os.unlink(fp)

def speech_text(d, lang):
    t = SPEECH_TEMPLATES.get(lang, SPEECH_TEMPLATES["en"])
    return t.format(
        city=d["name"], desc=d["weather"][0]["description"],
        temp=round(d["main"]["temp"]), feels=round(d["main"]["feels_like"]),
        humidity=d["main"]["humidity"], wind=round(d["wind"]["speed"],1)
    )


# ── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")

    sel_lang = st.selectbox("🌐 Language", list(LANGUAGES.keys()), index=0)
    lang = LANGUAGES[sel_lang]

    units_label = st.radio("🌡️ Unit", ["°C Celsius","°F Fahrenheit","K Kelvin"])
    unit_code = {"°C Celsius":"metric","°F Fahrenheit":"imperial","K Kelvin":"standard"}[units_label]
    unit_sym  = {"metric":"°C","imperial":"°F","standard":"K"}[unit_code]

    st.markdown("---")
    st.markdown("### 🌍 Quick Cities")

    for ci, (continent, cities) in enumerate(WORLD_CITIES.items()):
        with st.expander(continent, expanded=False):
            for idx, city in enumerate(cities):
                if st.button(city, key=f"qc_{ci}_{idx}_{city}", use_container_width=True):
                    st.session_state["city"] = city

    st.markdown("---")
    st.markdown("""<div style='color:#334155;font-size:0.78rem'>
    🌤️ <b style='color:#6366f1'>WeatherSphere v2</b><br>
    Responsive · Multilingual · Voice<br><br>
    Data: OpenWeatherMap
    </div>""", unsafe_allow_html=True)


# ── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="ws-header">
  <div class="ws-logo">🌤️ WeatherSphere</div>
  <div class="ws-tagline">Real-time weather · 15 languages · Voice · Global cities</div>
</div>
""", unsafe_allow_html=True)

# ── SEARCH ─────────────────────────────────────────────────────────────────────
c1, c2 = st.columns([5, 1])
with c1:
    city_val = st.text_input("city", value=st.session_state.get("city","Ahmedabad"),
                              placeholder="Search any city worldwide…", label_visibility="collapsed")
    st.session_state["city"] = city_val
with c2:
    search = st.button("🔍 Search", use_container_width=True)

# ── FETCH ──────────────────────────────────────────────────────────────────────
city = st.session_state.get("city","Ahmedabad").strip()
data, err = get_weather(city, unit_code)

if err:
    st.markdown(f"""<div style='background:rgba(239,68,68,.12);border:1px solid rgba(239,68,68,.35);
    border-radius:14px;padding:1rem;color:#fca5a5;margin-top:0.5rem'>❌ {err}</div>""",
    unsafe_allow_html=True)
    st.stop()

if not data:
    st.markdown("""
    <div class="welcome">
      <div class="welcome-ico">🌍</div>
      <div class="welcome-h">Search any city to see live weather</div>
      <div class="welcome-sub">Real-time data · 5-day forecast · Air quality · Voice in 15 languages</div>
      <div class="feature-grid">
        <div class="feat-item"><div class="feat-ico">🌡️</div><div class="feat-lbl">Live Temperature</div></div>
        <div class="feat-item"><div class="feat-ico">📅</div><div class="feat-lbl">5-Day Forecast</div></div>
        <div class="feat-item"><div class="feat-ico">⏰</div><div class="feat-lbl">Hourly Timeline</div></div>
        <div class="feat-item"><div class="feat-ico">🌫️</div><div class="feat-lbl">Air Quality</div></div>
        <div class="feat-item"><div class="feat-ico">🔊</div><div class="feat-lbl">Voice in 15 Languages</div></div>
        <div class="feat-item"><div class="feat-ico">🗺️</div><div class="feat-lbl">Location Map</div></div>
      </div>
    </div>""", unsafe_allow_html=True)
    st.stop()

# ── DATA EXTRACTION ────────────────────────────────────────────────────────────
lat, lon     = data["coord"]["lat"], data["coord"]["lon"]
emoji        = wx_emoji(data["weather"][0]["main"])
temp         = round(data["main"]["temp"])
feels        = round(data["main"]["feels_like"])
temp_max     = round(data["main"]["temp_max"])
temp_min     = round(data["main"]["temp_min"])
hum          = data["main"]["humidity"]
pres         = data["main"]["pressure"]
wind_spd     = round(data["wind"]["speed"], 1)
wind_deg     = data["wind"].get("deg", 0)
vis          = data.get("visibility", 0) // 1000
clouds       = data.get("clouds", {}).get("all", 0)
rain         = data.get("rain", {}).get("1h", 0)
snow         = data.get("snow", {}).get("1h", 0)
sunrise_ts   = datetime.fromtimestamp(data["sys"]["sunrise"]).strftime("%H:%M")
sunset_ts    = datetime.fromtimestamp(data["sys"]["sunset"]).strftime("%H:%M")
local_time   = datetime.utcnow() + timedelta(seconds=data.get("timezone",0))
tz_offset    = data.get("timezone",0)//3600
tz_str       = f"UTC{'+' if tz_offset>=0 else ''}{tz_offset}"

forecast     = get_forecast(city, unit_code)
air          = get_air(lat, lon)

# ── ROW 1 — MAIN CARD + METRICS ───────────────────────────────────────────────
col_main, col_metrics = st.columns([1, 1.6], gap="medium")

with col_main:
    st.markdown(f"""
    <div class="g-card" style="text-align:center">
      <div class="main-emoji">{emoji}</div>
      <div class="main-city">📍 {data["name"]}</div>
      <div class="main-country">{data["sys"]["country"]} &nbsp;·&nbsp; {local_time.strftime("%a, %d %b %Y")}</div>
      <div class="main-temp">{temp}{unit_sym}</div>
      <div class="main-desc">{data["weather"][0]["description"]}</div>
      <div class="main-hl">
        <span>Feels like <b style="color:#f1f5f9">{feels}{unit_sym}</b></span>
        <span>↑ <b style="color:#ef4444">{temp_max}{unit_sym}</b></span>
        <span>↓ <b style="color:#38bdf8">{temp_min}{unit_sym}</b></span>
      </div>
      <div class="sun-row" style="margin-top:1rem">
        <div class="sun-box">
          <div class="sun-ico">🌅</div>
          <div class="sun-time">{sunrise_ts}</div>
          <div class="sun-lbl">Sunrise</div>
        </div>
        <div class="sun-box">
          <div class="sun-ico">🕐</div>
          <div class="sun-time">{local_time.strftime("%H:%M")}</div>
          <div class="sun-lbl">Local Time</div>
        </div>
        <div class="sun-box">
          <div class="sun-ico">🌇</div>
          <div class="sun-time">{sunset_ts}</div>
          <div class="sun-lbl">Sunset</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Speak button
    st.markdown('<div class="speak-btn">', unsafe_allow_html=True)
    if st.button(f"🔊 Speak in {lang['label']}", use_container_width=True):
        txt = speech_text(data, lang["code"])
        fp  = tts_play(txt, lang["gtts"])
        if fp:
            autoplay(fp)
            with st.expander("📝 Speech text"):
                st.write(txt)
    st.markdown('</div>', unsafe_allow_html=True)

with col_metrics:
    # 6 metrics
    metrics = [
        ("💧", f"{hum}%",           "Humidity"),
        ("🌬️", f"{wind_spd} m/s",  "Wind Speed"),
        ("🧭", wind_dir(wind_deg),   "Direction"),
        ("🔵", f"{pres} hPa",        "Pressure"),
        ("👁️", f"{vis} km",          "Visibility"),
        ("☁️", f"{clouds}%",         "Cloud Cover"),
    ]
    met_html = '<div class="g-card"><div class="sec-title">Detailed Metrics</div><div class="met-grid">'
    for ico, val, lbl in metrics:
        met_html += f'<div class="met-item"><div class="met-ico">{ico}</div><div class="met-val">{val}</div><div class="met-lbl">{lbl}</div></div>'
    met_html += '</div>'

    # Progress bars
    met_html += f'''
    <div class="prog-wrap">
      <div class="prog-head"><span>💧 Humidity</span><span>{hum}%</span></div>
      <div class="prog-track"><div class="prog-fill" style="width:{hum}%"></div></div>
    </div>
    <div class="prog-wrap">
      <div class="prog-head"><span>☁️ Cloud Cover</span><span>{clouds}%</span></div>
      <div class="prog-track"><div class="prog-fill" style="width:{clouds}%;background:linear-gradient(90deg,#94a3b8,#cbd5e1)"></div></div>
    </div>
    <div class="prog-wrap">
      <div class="prog-head"><span>👁️ Visibility</span><span>{min(vis,10)}/10 km</span></div>
      <div class="prog-track"><div class="prog-fill" style="width:{min(vis,10)*10}%;background:linear-gradient(90deg,#34d399,#0ea5e9)"></div></div>
    </div>
    '''

    # Precipitation
    if rain or snow:
        prec = rain or snow
        label = "🌧️ Rain (1h)" if rain else "❄️ Snow (1h)"
        met_html += f'<div class="info-row" style="margin-top:0.5rem"><span class="info-key">{label}</span><span class="info-val">{prec} mm</span></div>'

    # Air Quality
    if air:
        aqi_val = air["list"][0]["main"]["aqi"]
        al, ac, ae = aqi_info(aqi_val)
        comp = air["list"][0]["components"]
        pm25 = f'{comp.get("pm2_5",0):.1f}'
        pm10 = f'{comp.get("pm10",0):.1f}'
        o3   = f'{comp.get("o3",0):.1f}'
        no2  = f'{comp.get("no2",0):.1f}'
        met_html += (
            '<div class="sec-title" style="margin-top:1rem">Air Quality</div>'
            '<div class="aqi-row">'
            f'<span class="aqi-badge {ac}">{ae} {al}</span>'
            f'<span class="aqi-detail">PM2.5 <b>{pm25}</b> &middot; PM10 <b>{pm10}</b> &middot; O&#8323; <b>{o3}</b> &middot; NO&#8322; <b>{no2}</b></span>'
            '</div>'
        )

    met_html += '</div>'
    st.markdown(met_html, unsafe_allow_html=True)


# ── ROW 2 — 5-DAY FORECAST ────────────────────────────────────────────────────
if forecast:
    st.markdown('<div class="sec-title">📅 5-Day Forecast</div>', unsafe_allow_html=True)
    daily = {}
    for item in forecast["list"]:
        day  = datetime.fromtimestamp(item["dt"]).strftime("%A")
        date = datetime.fromtimestamp(item["dt"]).strftime("%d %b")
        if day not in daily:
            daily[day] = {"date":date,"temps":[],"desc":item["weather"][0]["main"]}
        daily[day]["temps"].append(item["main"]["temp"])

    fc_html = '<div class="g-card"><div class="fc-grid">'
    for day, info in list(daily.items())[:5]:
        avg = sum(info["temps"])/len(info["temps"])
        mx  = max(info["temps"])
        mn  = min(info["temps"])
        ico = wx_emoji(info["desc"])
        fc_html += f'''
        <div class="fc-card">
          <div class="fc-day">{day[:3]}</div>
          <div class="fc-date">{info["date"]}</div>
          <div class="fc-ico">{ico}</div>
          <div class="fc-avg">{round(avg)}{unit_sym}</div>
          <div class="fc-range">
            <span style="color:#ef4444">{round(mx)}°</span>
            <span style="color:#334155"> / </span>
            <span style="color:#38bdf8">{round(mn)}°</span>
          </div>
          <div class="fc-desc">{info["desc"]}</div>
        </div>'''
    fc_html += '</div></div>'
    st.markdown(fc_html, unsafe_allow_html=True)


# ── ROW 3 — HOURLY ────────────────────────────────────────────────────────────
if forecast:
    st.markdown('<div class="sec-title">⏰ 24-Hour Outlook</div>', unsafe_allow_html=True)
    hr_html = '<div class="g-card"><div class="hr-grid">'
    for item in forecast["list"][:8]:
        hr  = datetime.fromtimestamp(item["dt"]).strftime("%H:%M")
        ico = wx_emoji(item["weather"][0]["main"])
        t   = round(item["main"]["temp"])
        pop = int(item.get("pop",0)*100)
        hr_html += f'''
        <div class="hr-card">
          <div class="hr-time">{hr}</div>
          <div class="hr-ico">{ico}</div>
          <div class="hr-temp">{t}{unit_sym}</div>
          <div class="hr-pop">💧{pop}%</div>
        </div>'''
    hr_html += '</div></div>'
    st.markdown(hr_html, unsafe_allow_html=True)


# ── ROW 4 — MAP + DETAILS ─────────────────────────────────────────────────────
col_map, col_info = st.columns([1.2, 1], gap="medium")

with col_map:
    st.markdown('<div class="sec-title">🗺️ Location Map</div>', unsafe_allow_html=True)
    st.markdown('<div class="g-card" style="padding:0.8rem">', unsafe_allow_html=True)
    import pandas as pd
    st.map(pd.DataFrame({"lat":[lat],"lon":[lon]}), zoom=8, use_container_width=True)
    st.markdown(f'<div style="text-align:center;color:#475569;font-size:0.78rem;margin-top:0.4rem">📍 {lat:.4f}°, {lon:.4f}°</div>',
                unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col_info:
    st.markdown('<div class="sec-title">🌍 Weather Details</div>', unsafe_allow_html=True)
    details = [
        ("🕐 Local Time",      local_time.strftime("%H:%M:%S")),
        ("🌐 Timezone",         tz_str),
        ("🌡️ Pressure",        f"{pres} hPa"),
        ("👁️ Visibility",       f"{vis} km"),
        ("💨 Wind Speed",       f"{wind_spd} m/s"),
        ("🧭 Wind Dir",         f"{wind_deg}° ({wind_dir(wind_deg)})"),
        ("☁️ Cloud Cover",      f"{clouds}%"),
        ("💧 Humidity",         f"{hum}%"),
        ("🌅 Sunrise",          sunrise_ts),
        ("🌇 Sunset",           sunset_ts),
        ("📍 Coordinates",      f"{lat:.2f}°, {lon:.2f}°"),
        ("🏙️ Country",          data["sys"]["country"]),
    ]
    info_html = '<div class="g-card">'
    for k, v in details:
        info_html += f'<div class="info-row"><span class="info-key">{k}</span><span class="info-val">{v}</span></div>'
    info_html += '</div>'
    st.markdown(info_html, unsafe_allow_html=True)


# ── ROW 5 — WEATHER TIPS ──────────────────────────────────────────────────────
cond = data["weather"][0]["main"].lower()
tips = []
if "rain" in cond or "drizzle" in cond: tips.append("☔ Carry an umbrella today.")
if "snow" in cond:                       tips.append("🧣 Dress warm — snow expected.")
if "thunder" in cond:                    tips.append("⚡ Stay indoors, thunderstorm alert!")
if hum > 80:                             tips.append("💦 Very humid — stay hydrated.")
if vis < 3:                              tips.append("🌫️ Low visibility — drive carefully.")
if wind_spd > 10:                        tips.append("💨 Strong winds — secure loose objects.")
if temp > 35:                            tips.append("🥵 Extreme heat — avoid direct sun.")
if temp < 5:                             tips.append("🥶 Very cold — wear layers.")

if tips:
    st.markdown('<div class="sec-title">💡 Weather Tips</div>', unsafe_allow_html=True)
    tips_html = '<div class="g-card" style="display:flex;flex-wrap:wrap;gap:0.6rem">'
    for tip in tips:
        tips_html += f'<div style="background:rgba(99,102,241,.12);border:1px solid rgba(99,102,241,.25);border-radius:10px;padding:0.45rem 0.9rem;font-size:0.82rem;color:#a5b4fc">{tip}</div>'
    tips_html += '</div>'
    st.markdown(tips_html, unsafe_allow_html=True)


# ── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='text-align:center;padding:1.5rem 0 0.5rem;color:#1e293b;font-size:0.75rem'>
  🌤️ WeatherSphere · Powered by OpenWeatherMap · Built with Streamlit
</div>
""", unsafe_allow_html=True)
