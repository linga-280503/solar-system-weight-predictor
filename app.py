import streamlit as st
import pandas as pd
import streamlit.components.v1 as components
import uuid
from pathlib import Path
import base64

# ========================================================= 
# 🎨 COLORS
# =========================================================
CHOOSE_COLOR     = "#FFD166"
GUESS_COLOR      = "#22D3EE"
GUESS_SUB_COLOR  = "#A78BFA"
WHITE            = "#FFFFFF"

# --------------------------------------------------------- 
# DATA
# ---------------------------------------------------------
GRAVITY_FACTORS = {
    "Mercury": 0.38, "Venus": 0.91, "Earth": 1.00, "Moon": 0.165, "Mars": 0.38,
    "Jupiter": 2.34, "Saturn": 1.06, "Uranus": 0.92, "Neptune": 1.19, "Pluto": 0.06,
}

PLANET_FACTS = {
    "Mercury": "Smallest planet. Extreme temperature changes!",
    "Venus": "Hottest planet because of thick greenhouse atmosphere.",
    "Earth": "Only known planet to support life 🌍",
    "Moon": "Your weight becomes ~1/6th on the Moon 🌙",
    "Mars": "The Red Planet 🔴",
    "Jupiter": "Largest planet. Super strong gravity!",
    "Saturn": "Famous rings 💍",
    "Uranus": "Rotates sideways — unique tilt 😄",
    "Neptune": "Strongest winds in the Solar System 🌪️",
    "Pluto": "Dwarf planet, tiny gravity!",
}

PLANET_IMAGES = {
    "Mercury": "https://solarsystem.nasa.gov/system/stellar_items/image_files/2_feature_1600x900_mercury.jpg",
    "Venus":   "https://solarsystem.nasa.gov/system/stellar_items/image_files/3_feature_1600x900_venus.jpg",
    "Earth":   "https://solarsystem.nasa.gov/system/stellar_items/image_files/4_earth.jpg",
    "Moon":    "https://solarsystem.nasa.gov/system/feature_items/images/508_Moon_1600.jpg",
    "Mars":    "https://solarsystem.nasa.gov/system/stellar_items/image_files/6_mars.jpg",
    "Jupiter": "https://solarsystem.nasa.gov/system/resources/detail_files/2486_stsci-h-p1936a_1800.jpg",
    "Saturn":  "https://solarsystem.nasa.gov/system/stellar_items/image_files/38_saturn_1600x900.jpg",
    "Uranus":  "https://solarsystem.nasa.gov/system/downloadable_items/786_PIA18182.jpg",
    "Neptune": "https://solarsystem.nasa.gov/system/stellar_items/image_files/90_feature_1600x900_4.jpg",
    "Pluto":   "https://solarsystem.nasa.gov/system/downloadable_items/1192_pluto_natural_color_20150714.png",
}

# Local videos (keep these files under assets/videos/)
PLANET_VIDEOS = {
    "Mercury": "assets/videos/MERCURY.mp4",
    "Venus":   "assets/videos/VENUS.mp4",
    "Earth":   "assets/videos/EARTH.mp4",
    "Moon":    "assets/videos/MOON.mp4",
    "Mars":    "assets/videos/MARS.mp4",
    "Jupiter": "assets/videos/JUPITER.mp4",
    "Saturn":  "assets/videos/SATURN.mp4",
    "Uranus":  "assets/videos/URANUS.mp4",
    "Neptune": "assets/videos/NEPTUNE.mp4",
    "Pluto":   "assets/videos/PLUTO.mp4",
}

# ---------------------------------------------------------
# PAGE CONFIG (only once)
# ---------------------------------------------------------
st.set_page_config(page_title="🪐 Solar System Weight Predictor", page_icon="🪐", layout="wide")

# ---------------------------------------------------------
# SIDEBAR SETTINGS
# ---------------------------------------------------------
st.sidebar.title("⚙️ Settings")
enable_animation  = st.sidebar.toggle("✨ Enable Space Animation", value=True)
reduce_motion     = st.sidebar.toggle("🧘 Reduce Motion (Accessibility)", value=False)
enable_table_anim = st.sidebar.toggle("✨ Animated Table", value=True)
ANIMATE = enable_animation and (not reduce_motion)

# ---------------------------------------------------------
# ✅ Load CSS (external + fallback)
# ---------------------------------------------------------
css_path = Path(__file__).parent / "assets" / "styles.css"
if css_path.exists():
    st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
else:
    # Minimal fallback styles + dark selectbox (sidebar)
    st.markdown("""
    <style>
      /* Dark sidebar selectbox */
      section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] {
        background: #0b1220 !important; color: #fff !important; border-radius: 10px; border: 1px solid rgba(255,255,255,0.18);
      }
      section[data-testid="stSidebar"] .stSelectbox svg { color: #fff !important; }
      section[data-testid="stSidebar"] .stNumberInput input { background: #0b1220; color: #fff; }
      section[data-testid="stSidebar"] label { color: #e5e7eb; font-weight: 700; }
      .card {
        background: rgba(2,6,23,0.92); border: 1px solid rgba(255,255,255,0.12);
        border-radius: 16px; padding: 16px; color: #e5e7eb;
        box-shadow: 0 16px 45px rgba(0,0,0,0.45); backdrop-filter: blur(8px);
      }
      .small { margin: 4px 0; font-size: 14px; opacity: .9; }
      .big   { margin: 4px 0; font-size: 28px; font-weight: 900; }
      /* Space layers (basic) */
      .nebula,.stars,.stars2{position:fixed; inset:0; z-index:-1;}
      .nebula{background: radial-gradient(800px 500px at 20% 30%, rgba(124,58,237,.25), transparent),
                               radial-gradient(600px 400px at 80% 70%, rgba(34,211,238,.2), transparent);}
      .stars{background-image: radial-gradient(2px 2px at 20% 30%, rgba(255,255,255,.8), transparent),
                               radial-gradient(1.5px 1.5px at 60% 50%, rgba(255,255,255,.6), transparent);}
      .stars2{background-image: radial-gradient(2px 2px at 40% 80%, rgba(255,255,255,.7), transparent),
                                radial-gradient(1.5px 1.5px at 75% 20%, rgba(255,255,255,.5), transparent);}
    </style>
    """, unsafe_allow_html=True)

# Optional animation CSS
if ANIMATE:
    st.markdown("""
    <style>
      .stars  { animation: drift 16s linear infinite; }
      .stars2 { animation: driftSlow 26s linear infinite; }
      .nebula { animation: floatNebula 10s ease-in-out infinite; }
      @keyframes drift     { from{transform:translateX(0)} to{transform:translateX(-120px)} }
      @keyframes driftSlow { from{transform:translateX(0)} to{transform:translateX(180px)} }
      @keyframes floatNebula { 0%{transform:translateY(0)} 50%{transform:translateY(12px)} 100%{transform:translateY(0)} }
    </style>
    """, unsafe_allow_html=True)

# Space layers (visual)
st.markdown('<div class="nebula"></div><div class="stars"></div><div class="stars2"></div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# FUNCTIONS
# ---------------------------------------------------------
def calc_weight(earth_w, factor):
    return earth_w * factor

def format_weight(w_kg, unit):
    if unit == "kg":
        return f"{w_kg:.2f} kg"
    return f"{(w_kg / 0.45359237):.2f} lbs"

def bmi_category(b):
    if b < 18.5: return "Underweight"
    if b < 25:   return "Normal"
    if b < 30:   return "Overweight"
    return "Obese"

def render_colorful_table(df, highlight_body=None, enable_anim=True, height=380):
    table_id = f"tbl_{uuid.uuid4().hex}"
    gvals = df["Gravity Factor"].astype(float).tolist()
    gmin, gmax = min(gvals), max(gvals)

    def pct(g):
        if gmax == gmin: return 70
        p = (g - gmin) / (gmax - gmin)
        return int(10 + p * 90)

    rows = ""
    for _, r in df.iterrows():
        body = str(r["Body"])
        gf = float(r["Gravity Factor"])
        wt = str(r["Weight"])
        bar = pct(gf)
        active = "active" if (highlight_body == body) else ""
        rows += f"""
        <tr class="row {active}">
          <td class="cell body">{body}</td>
          <td class="cell gf">
            <span class="pill">{gf:.3f}×</span>
            <div class="track"><div class="fill" style="width:{bar}%"></div></div>
          </td>
          <td class="cell wt">{wt}</td>
        </tr>
        """

    anim_css = "" if not enable_anim else """
    .row{ position:relative; }
    .row::after{
      content:"";
      position:absolute; inset:0;
      background: linear-gradient(120deg, transparent 20%, rgba(255,255,255,0.10) 45%, transparent 65%);
      transform: translateX(-120%);
      animation: sweep 2.6s linear infinite;
      pointer-events:none;
    }
    @keyframes sweep{ 0%{transform:translateX(-120%)} 100%{transform:translateX(120%)} }
    """

    html = f"""
    <style>
      #{table_id} .tbl-wrap {{
        width: 100%;
        overflow-x: auto;
        border-radius: 16px;
        border: 1px solid rgba(255,255,255,0.16);
        background: rgba(2,6,23,0.92);
        backdrop-filter: blur(10px);
        box-shadow: 0 16px 45px rgba(0,0,0,0.45);
      }}
      #{table_id} table.tbl {{
        width: 100%;
        border-collapse: collapse;
        min-width: 560px;
        font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Arial;
      }}
      #{table_id} thead th {{
        text-align: left;
        padding: 12px 14px;
        font-weight: 900;
        color: #FFFFFF;
        background: linear-gradient(90deg, rgba(124,58,237,0.55), rgba(34,211,238,0.40), rgba(244,114,182,0.35));
        border-bottom: 1px solid rgba(255,255,255,0.14);
        position: sticky; top: 0; z-index: 2;
      }}
      #{table_id} tbody tr:nth-child(odd) {{ background: rgba(255,255,255,0.03); }}
      #{table_id} td.cell {{
        padding: 12px 14px;
        color: rgba(255,255,255,0.95);
        border-bottom: 1px solid rgba(255,255,255,0.08);
        font-size: 14px;
      }}
      #{table_id} td.body {{ font-weight: 900; }}
      #{table_id} .pill {{
        display:inline-block; padding: 4px 10px; border-radius: 999px;
        font-weight: 900; color: #FFFFFF;
        background: rgba(0,0,0,0.35);
        border: 1px solid rgba(255,255,255,0.18);
        margin-bottom: 8px;
      }}
      #{table_id} .track {{
        height: 8px; border-radius: 999px;
        background: rgba(255,255,255,0.10);
        border: 1px solid rgba(255,255,255,0.12);
        overflow: hidden;
      }}
      #{table_id} .fill {{
        height: 100%; border-radius: 999px;
        background: linear-gradient(90deg, rgba(34,211,238,0.85), rgba(244,114,182,0.90));
      }}
      #{table_id} tbody tr.active {{
        background: rgba(255, 209, 102, 0.14) !important;
        outline: 2px solid rgba(255, 209, 102, 0.45);
        outline-offset: -2px;
      }}
      {anim_css}
    </style>

    <div id="{table_id}">
      <div class="tbl-wrap">
        <table class="tbl">
          <thead><tr><th>🪐 Body</th><th>🧲 Gravity Factor</th><th>⚖️ Weight</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
    </div>
    """
    components.html(html, height=height, scrolling=True)

@st.cache_data(show_spinner=False)
def path_to_data_url_mp4(path_str: str) -> str | None:
    """Read a local MP4 file and return a base64 data URL suitable for <video> src."""
    p = Path(path_str)
    if not p.exists():
        return None
    try:
        data = p.read_bytes()
        b64 = base64.b64encode(data).decode("utf-8")
        return f"data:video/mp4;base64,{b64}"
    except Exception as e:
        st.error(f"Error reading video file: {e}")
        return None

def render_video_html(player_placeholder, video_src: str, radius: int = 16):
    """Render clean <video> (no controls) into the given placeholder."""
    player_placeholder.markdown(
        f"""
        <div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;border-radius:{radius}px;">
          <video autoplay loop muted playsinline
            style="position:absolute;top:0;left:0;width:50%;height:50%;object-fit:cover;border-radius:{radius}px;"
            src="{video_src}">
          </video>
        </div>
        """,
        unsafe_allow_html=True,
    )

def show_planet_media(planet: str, border_radius: int = 16):
    """Render the selected planet's video (always NO controls)."""
    video_path = PLANET_VIDEOS.get(planet)
    if not video_path:
        st.warning(f"⚠️ No video mapped for **{planet}**.")
        return
    player = st.empty()
    data_url = path_to_data_url_mp4(video_path)
    if not data_url:
        player.error(f"Could not load: {video_path}")
        return
    render_video_html(player, data_url, radius=border_radius)

# ---------------------------------------------------------
# SIDEBAR INPUTS  (👉 Only place where planet is selected)
# ---------------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.header("👤 Input")

name = st.sidebar.text_input("Your Name", value="Astronaut")
unit = st.sidebar.radio("Unit", ["kg", "lbs"], horizontal=True)
weight_input = st.sidebar.number_input(f"Your Weight ({unit})", min_value=1.0, max_value=900.0, value=60.0, step=0.5)
earth_weight_kg = weight_input if unit == "kg" else weight_input * 0.45359237

st.sidebar.markdown(f"<h3 style='color:{CHOOSE_COLOR}; margin-bottom:0;'>🪐 Choose Planet / Moon</h3>", unsafe_allow_html=True)
st.sidebar.markdown("<div class='choosebox'>", unsafe_allow_html=True)
selected_body = st.sidebar.selectbox("", list(GRAVITY_FACTORS.keys()), key="choose_body", label_visibility="collapsed")
st.sidebar.markdown("</div>", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.subheader("➕ Optional: BMI")
height_cm = st.sidebar.number_input("Height (cm)", min_value=50.0, max_value=250.0, value=170.0, step=1.0)

# ---------------------------------------------------------
# CALCULATIONS
# ---------------------------------------------------------
def calc_weight_on(body):
    return calc_weight(earth_weight_kg, GRAVITY_FACTORS[body])

selected_factor = GRAVITY_FACTORS[selected_body]
selected_weight_kg = calc_weight_on(selected_body)

# Table data
_df = {
    "Body": list(GRAVITY_FACTORS.keys()),
    "Gravity Factor": [GRAVITY_FACTORS[b] for b in GRAVITY_FACTORS.keys()],
    "Weight": [format_weight(calc_weight_on(b), unit) for b in GRAVITY_FACTORS.keys()],
}
df_table = pd.DataFrame(_df)

# History
if "history" not in st.session_state:
    st.session_state.history = []

st.session_state.history.insert(0, {
    "Name": name,
    "Earth Weight": format_weight(earth_weight_kg, unit),
    "Body": selected_body,
    "Result": format_weight(selected_weight_kg, unit)
})
st.session_state.history = st.session_state.history[:5]
df_hist = pd.DataFrame(st.session_state.history)

# BMI
height_m = height_cm / 100
bmi = earth_weight_kg / (height_m ** 2)

# ---------------------------------------------------------
# MAIN UI
# ---------------------------------------------------------
st.title("🪐 Solar System Weight Predictor")
st.caption("✅ Sidebar controls drive everything: planet choice updates the video + results automatically.")

# 1) Video area — changes when you change the sidebar "Choose Planet / Moon"
st.subheader(f"🎬 {selected_body} — Video")
show_planet_media(selected_body, border_radius=16)
st.caption("💡 Tip: Keep local videos optimized (≤1080p) for faster load.")

# 2) Summary + Image + Facts
left, right = st.columns([1.15, 1.0], gap="large")

with left:
    st.markdown(f"""
    <div class="card">
      <p class="small">👋 Hello</p>
      <p class="big">{name}</p>
      <p class="small">🌍 Earth Weight: <b>{format_weight(earth_weight_kg, unit)}</b></p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)

    img_url = PLANET_IMAGES.get(selected_body)
    c1, c2 = st.columns([0.58, 0.42], gap="medium")

    with c1:
        st.markdown(f"<div class='card'><p class='small'>🖼️ {selected_body} (Real Image)</p></div>", unsafe_allow_html=True)
        st.image(img_url, caption=f"{selected_body} (NASA)", use_container_width=True)

    with c2:
        st.markdown(f"""
        <div class="card">
          <p class="small">🪐 Weight on <b>{selected_body}</b></p>
          <p class="big">{format_weight(selected_weight_kg, unit)}</p>
          <p class="small">Gravity Factor: <b>{selected_factor}</b></p>
          <hr/>
          <p class="small">💡 {PLANET_FACTS[selected_body]}</p>
        </div>
        """, unsafe_allow_html=True)

with right:
    st.markdown(f"""
    <div class='card'>
      <p class='small'>📌 Comparison Summary</p>
      <p class='small'>Chart removed. Table gives clear comparison.</p>
      <hr/>
      <p class='small'>Selected: <b style="color:{CHOOSE_COLOR};">{selected_body}</b></p>
      <p class='small'>Your result: <b>{format_weight(selected_weight_kg, unit)}</b></p>
    </div>
    """, unsafe_allow_html=True)

# 3) Detailed table
st.subheader("📋 Detailed Table (Colorful + Responsive)")
render_colorful_table(df_table, highlight_body=selected_body, enable_anim=enable_table_anim, height=380)

# 4) Recent history
st.subheader("🕒 Recent History (Styled)")
hist_for_table = pd.DataFrame({
    "Body": df_hist["Body"] if not df_hist.empty else [],
    "Gravity Factor": [GRAVITY_FACTORS[b] for b in df_hist["Body"]] if not df_hist.empty else [],
    "Weight": df_hist["Result"] if not df_hist.empty else []
})
if hist_for_table.empty:
    st.info("No history yet. Change planet and it will appear here ✅")
else:
    render_colorful_table(hist_for_table, highlight_body=selected_body, enable_anim=False, height=280)

# 5) BMI
st.subheader("🧠 BMI")
st.write(f"**BMI:** {bmi:.2f} → **{bmi_category(bmi)}**")

# 6) 🎮 Fun Guess Game
st.markdown(f"<h3 style='color:{GUESS_COLOR}; margin-top:12px;'>🎮 Fun Guess Game</h3>", unsafe_allow_html=True)
st.markdown(f"<p style='color:{GUESS_SUB_COLOR}; font-weight:800; margin-bottom:6px;'>Guess your weight on:</p>", unsafe_allow_html=True)

st.markdown("<div class='guessbox'>", unsafe_allow_html=True)
guess_planet = st.selectbox("", ["Mars", "Moon", "Jupiter", "Saturn"], key="guess_game", label_visibility="collapsed")
st.markdown("</div>", unsafe_allow_html=True)

guess_value = st.number_input(f"Your guess ({unit})", min_value=0.0, value=0.0, step=0.5)

if st.button("Reveal Answer 🚀", key="reveal_btn"):
    actual = calc_weight_on(guess_planet)
    st.success(f"✅ Actual weight on **{guess_planet}**: **{format_weight(actual, unit)}**")
    st.info("Try again 😄 Gravity differences are fun!")

# 7) Download CSV
csv_bytes = df_table.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download Results (CSV)",
    data=csv_bytes,
    file_name="solar_system_weight_results.csv",
    mime="text/csv"
)

st.caption("Built with ❤️ using Python + Streamlit")