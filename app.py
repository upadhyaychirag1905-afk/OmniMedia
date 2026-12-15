import time
from pathlib import Path
import streamlit as st
from omnimedia import pipeline

st.set_page_config(
    page_title="OmniMedia AI",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

for key, default in {
    "video_path": None,
    "scene_graph": None,
    "render_time": 0.0,
    "logs": [],
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

SAMPLE_TOPICS = {
    "Custom": "",
    "Phishing Attacks": (
        "Explain how phishing attacks deceive users using spoofed emails and fake login pages, "
        "why credential harvesting succeeds, and three practical defenses like MFA and domain verification."
    ),
    "TCP Handshake": (
        "Break down how TCP establishes a reliable connection between a client and server using "
        "SYN, SYN-ACK, and ACK packets, and why sequence numbers prevent packet loss."
    ),
    "Gradient Descent": (
        "Explain how neural networks minimize prediction error using gradient descent, learning rates, "
        "and iterative weight updates across training epochs."
    ),
    "Zero-Trust Security": (
        "Explain the core principles of Zero-Trust network architecture: never trust, always verify, "
        "least-privilege access, and micro-segmentation."
    ),
}

ACCENT_PALETTES = {
    "Indigo": ("#6366F1", "rgba(99, 102, 241, 0.14)"),
    "Emerald": ("#10B981", "rgba(16, 185, 129, 0.14)"),
    "Cyan": ("#06B6D4", "rgba(6, 182, 212, 0.14)"),
    "Amber": ("#F59E0B", "rgba(245, 158, 11, 0.14)"),
    "Rose": ("#F43F5E", "rgba(244, 63, 94, 0.14)"),
}

with st.sidebar:
    st.markdown("### Studio Settings")
    aspect_ratio = st.selectbox(
        "Output Resolution",
        ["16:9 Landscape (1080p)", "9:16 Vertical (1080x1920)", "1:1 Square (1080x1080)"],
    )
    voice_profile = st.selectbox(
        "Narration Voice",
        [
            "en-IN-NeerjaNeural (Female)",
            "en-IN-PrabhatNeural (Male)",
            "en-US-AndrewNeural (Male)",
            "en-GB-SoniaNeural (Female)",
        ],
    )
    speech_rate = st.select_slider(
        "Narration Speed",
        options=["0.85x", "0.95x", "1.0x", "1.1x", "1.25x"],
        value="1.0x",
    )
    subtitle_style = st.selectbox(
        "Caption Style",
        ["Boxed Highlight", "Clean Outline", "Minimal Bottom", "Off"],
    )
    clip_pacing = st.slider("Max Clip Duration (sec)", min_value=3, max_value=10, value=6)

    st.divider()
    st.markdown("### Appearance")
    theme_mode = st.segmented_control("Theme", ["Dark", "Light"], default="Dark") or "Dark"
    accent_name = st.selectbox("Accent Color", list(ACCENT_PALETTES.keys()))
    card_radius = st.slider("Corner Radius", min_value=6, max_value=20, value=12)

accent_hex, accent_glow = ACCENT_PALETTES[accent_name]
is_dark = theme_mode == "Dark"

bg_main = "#090D16" if is_dark else "#F4F7FB"
bg_card = "#111827" if is_dark else "#FFFFFF"
bg_elevated = "#161F33" if is_dark else "#F8FAFC"
bg_sidebar = "#0D1320" if is_dark else "#FFFFFF"
text_primary = "#F8FAFC" if is_dark else "#0F172A"
text_muted = "#94A3B8" if is_dark else "#475569"
border_col = "#1E293B" if is_dark else "#CBD5E1"

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    #MainMenu, footer, .stDeployButton {{
        visibility: hidden;
        display: none;
    }}

    header[data-testid="stHeader"] {{
        background-color: {bg_main} !important;
        border-bottom: 1px solid {border_col};
    }}

    .stApp {{
        background: radial-gradient(circle at 15% 0%, {accent_glow} 0%, {bg_main} 42%);
        color: {text_primary};
    }}

    section[data-testid="stSidebar"] {{
        background-color: {bg_sidebar};
        border-right: 1px solid {border_col};
    }}

    .block-container {{
        padding-top: 3.2rem;
        padding-bottom: 2rem;
        max-width: 1380px;
    }}

    h1, h2, h3, h4, p, label, span, .stMarkdown {{
        color: {text_primary};
    }}

    .hero-box {{
        background: linear-gradient(135deg, {bg_card} 0%, {bg_elevated} 100%);
        border: 1px solid {border_col};
        border-left: 4px solid {accent_hex};
        border-radius: {card_radius}px;
        padding: 1.25rem 1.6rem;
        margin-bottom: 1.25rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.16);
    }}
    .hero-title {{
        font-size: 1.65rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin: 0;
        color: {text_primary};
    }}
    .hero-sub {{
        font-size: 0.92rem;
        color: {text_muted};
        margin: 0.25rem 0 0 0;
    }}
    .hero-badge {{
        background-color: {accent_glow};
        color: {accent_hex};
        border: 1px solid {accent_hex};
        padding: 0.35rem 0.85rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        white-space: nowrap;
    }}

    div[data-testid="stMetric"] {{
        background-color: {bg_card};
        border: 1px solid {border_col};
        border-top: 3px solid {accent_hex};
        padding: 1rem 1.2rem;
        border-radius: {card_radius}px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    }}
    div[data-testid="stMetricLabel"] p {{
        color: {text_muted} !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }}
    div[data-testid="stMetricValue"] {{
        font-size: 1.55rem !important;
        font-weight: 700 !important;
    }}

    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {bg_card};
        border: 1px solid {border_col} !important;
        border-radius: {card_radius}px !important;
    }}

    .stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, {accent_hex} 0%, {accent_hex}dd 100%) !important;
        border: none !important;
        color: #FFFFFF !important;
        border-radius: {card_radius}px !important;
        padding: 0.65rem 1.2rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.01em;
        box-shadow: 0 4px 14px {accent_glow};
    }}

    .stDownloadButton > button {{
        border-radius: {card_radius}px !important;
        border: 1px solid {border_col} !important;
        background-color: {bg_elevated} !important;
        color: {text_primary} !important;
        font-weight: 500 !important;
    }}

    .stTextArea textarea {{
        background-color: {bg_elevated} !important;
        color: {text_primary} !important;
        border: 1px solid {border_col} !important;
        border-radius: {card_radius}px !important;
        font-size: 0.95rem !important;
        line-height: 1.55 !important;
    }}

    button[data-baseweb="tab"] {{
        font-weight: 600 !important;
        font-size: 0.95rem !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: {accent_hex} !important;
        border-bottom-color: {accent_hex} !important;
    }}

    .stage-grid {{
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 0.75rem;
        margin-top: 0.75rem;
    }}
    .stage-item {{
        background-color: {bg_elevated};
        border: 1px solid {border_col};
        border-radius: {card_radius}px;
        padding: 0.85rem 1rem;
    }}
    .stage-num {{
        color: {accent_hex};
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}
    .stage-name {{
        color: {text_primary};
        font-size: 0.95rem;
        font-weight: 600;
        margin-top: 0.15rem;
    }}
    .stage-desc {{
        color: {text_muted};
        font-size: 0.8rem;
        margin-top: 0.2rem;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-box">
        <div>
            <div class="hero-title">OmniMedia AI</div>
            <div class="hero-sub">Automated scene planning, neural narration, stock media retrieval, and 1080p video composition</div>
        </div>
        <div class="hero-badge">1080p • CPU Pipeline</div>
    </div>
    """,
    unsafe_allow_html=True,
)

scenes = []
if st.session_state.scene_graph:
    raw_dump = st.session_state.scene_graph.model_dump()
    scenes = raw_dump.get("scenes", [])

col_m1, col_m2, col_m3, col_m4 = st.columns(4)
col_m1.metric("Build Time", f"{st.session_state.render_time:.2f}s" if st.session_state.render_time else "Ready")
col_m2.metric("Scenes", len(scenes) if scenes else "Auto")
col_m3.metric("Format", aspect_ratio.split(" ")[0])
col_m4.metric("Voice", voice_profile.split("-")[2].replace("Neural", ""))

st.write("")

tab_studio, tab_inspector, tab_arch = st.tabs(
    ["Create Video", "Scene Breakdown", "Logs & Scene JSON"]
)

with tab_studio:
    left_col, right_col = st.columns([0.48, 0.52], gap="large")

    with left_col:
        with st.container(border=True):
            st.markdown("#### Script & Topic Input")
            selected_preset = st.pills(
                "Quick Templates",
                options=list(SAMPLE_TOPICS.keys()),
                default="Custom",
            )
            default_text = SAMPLE_TOPICS.get(selected_preset or "Custom", "")

            text = st.text_area(
                "Topic or Notes",
                value=default_text,
                height=185,
                label_visibility="collapsed",
                placeholder="Enter a topic, article summary, or structured notes to convert into video...",
            )

            opt_c1, opt_c2 = st.columns(2)
            with opt_c1:
                quick_ratio = st.segmented_control(
                    "Aspect Ratio",
                    ["16:9", "9:16", "1:1"],
                    default=aspect_ratio.split(" ")[0],
                )
            with opt_c2:
                quick_subs = st.segmented_control(
                    "Subtitles",
                    ["Boxed", "Outline", "Off"],
                    default="Boxed",
                )

            st.write("")
            if st.button("Generate Video", type="primary", use_container_width=True, disabled=not text.strip()):
                st.session_state.logs = []
                status = st.status("Running video pipeline...", expanded=True)
                t_start = time.perf_counter()

                def log_step(msg: str):
                    st.session_state.logs.append(msg)
                    status.write(msg)

                try:
                    path, graph = pipeline.run(text, progress=log_step)
                    st.session_state.render_time = time.perf_counter() - t_start
                    st.session_state.video_path = str(path)
                    st.session_state.scene_graph = graph
                    status.update(label=f"Completed in {st.session_state.render_time:.2f}s", state="complete")
                    st.rerun()
                except Exception as e:
                    status.update(label="Build failed", state="error")
                    st.error(str(e))

    with right_col:
        with st.container(border=True):
            st.markdown("#### Video Output")
            if st.session_state.video_path and Path(st.session_state.video_path).exists():
                video_file = Path(st.session_state.video_path)
                st.video(str(video_file))

                dl1, dl2 = st.columns(2)
                with dl1:
                    with open(video_file, "rb") as f:
                        st.download_button(
                            "Download MP4",
                            f,
                            file_name=video_file.name,
                            mime="video/mp4",
                            use_container_width=True,
                        )
                with dl2:
                    if st.session_state.scene_graph:
                        st.download_button(
                            "Download Scene JSON",
                            data=st.session_state.scene_graph.model_dump_json(indent=2),
                            file_name="scene_graph.json",
                            mime="application/json",
                            use_container_width=True,
                        )
            else:
                st.caption("Select a template or paste your notes on the left to build a video.")
                st.markdown(
                    """
                    <div class="stage-grid">
                        <div class="stage-item">
                            <div class="stage-num">Stage 01</div>
                            <div class="stage-name">Scene Graph</div>
                            <div class="stage-desc">Breaks text into timed narration & visual cues</div>
                        </div>
                        <div class="stage-item">
                            <div class="stage-num">Stage 02</div>
                            <div class="stage-name">Neural Voiceover</div>
                            <div class="stage-desc">Synthesizes speech & word-level timestamps</div>
                        </div>
                        <div class="stage-item">
                            <div class="stage-num">Stage 03</div>
                            <div class="stage-name">Visual Matching</div>
                            <div class="stage-desc">Fetches 1080p stock clips per scene</div>
                        </div>
                        <div class="stage-item">
                            <div class="stage-num">Stage 04</div>
                            <div class="stage-name">FFmpeg Render</div>
                            <div class="stage-desc">Merges audio, video & burned-in captions</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

with tab_inspector:
    if scenes:
        for idx, scene in enumerate(scenes, start=1):
            with st.container(border=True):
                c1, c2 = st.columns([0.72, 0.28])
                with c1:
                    st.markdown(f"**Scene {idx}**")
                    st.write(scene.get("narration") or scene.get("text") or str(scene))
                with c2:
                    keywords = scene.get("search_query") or scene.get("keywords") or scene.get("visual") or "Auto"
                    st.caption("Visual Search Query")
                    st.code(str(keywords), language="text")
    else:
        st.info("Generate a video first to view the scene-by-scene breakdown.")

with tab_arch:
    if st.session_state.logs:
        with st.expander("Build Logs", expanded=True):
            for entry in st.session_state.logs:
                st.text(entry)

    if st.session_state.scene_graph:
        st.json(st.session_state.scene_graph.model_dump())
    else:
        st.info("Scene graph JSON and build logs will appear here after generation.")
