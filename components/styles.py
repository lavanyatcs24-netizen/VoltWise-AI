import streamlit as st


def load_styles():
    st.markdown(
        """
        <style>
        :root {
          color-scheme: dark;
          --canvas:#0a111b;
          --canvas-raised:#0e1825;
          --sidebar:#080f18;
          --panel:#111d2b;
          --panel-raised:#152437;
          --line:#213247;
          --line-bright:#2a4158;
          --ink:#e7f0f7;
          --muted:#91a5b8;
          --faint:#657c91;
          --emerald:#35d49a;
          --teal:#2dd4bf;
          --cyan:#48c9f5;
          --blue:#63a9ff;
          --amber:#f5b860;
        }
        html, body, [class*="css"], [data-testid="stAppViewContainer"] {
          font-family:Inter,"Segoe UI",Roboto,Arial,sans-serif;
          color:var(--ink);
          background:var(--canvas);
        }
        .stApp {
          background:
            radial-gradient(ellipse at 68% -12%, rgba(35,111,125,.15), transparent 34%),
            linear-gradient(160deg,#0b1420 0%,#09111b 55%,#0b1521 100%);
        }
        [data-testid="stMain"] { background:transparent; }
        [data-testid="stMainBlockContainer"] {
          max-width:1680px;
          padding:1.55rem clamp(1.2rem,2.1vw,2.35rem) 2.5rem;
        }
        [data-testid="stHeader"] {
          background:rgba(9,17,27,.88);
          border-bottom:1px solid rgba(47,69,89,.35);
          backdrop-filter:blur(16px);
        }
        [data-testid="stToolbar"] { right:1rem; }
        [data-testid="stSidebar"] {
          background:
            radial-gradient(ellipse at 15% 0%,rgba(30,93,99,.13),transparent 40%),
            linear-gradient(180deg,#0b1420 0%,#080f18 100%);
          border-right:1px solid #1a2a3c;
          min-width:250px;
          max-width:250px;
        }
        [data-testid="stSidebar"] > div:first-child {
          padding:1.05rem .8rem 1rem;
          height:100vh;
        }
        [data-testid="stSidebar"] [data-testid="stImage"] { padding:3px 8px 10px; }
        [data-testid="stSidebarNav"] { padding-top:8px; }
        [data-testid="stSidebarNav"] p {
          color:#668096;
          font-size:9px;
          font-weight:750;
          letter-spacing:1.45px;
          text-transform:uppercase;
        }
        [data-testid="stSidebarNav"] ul { gap:4px; }
        [data-testid="stSidebarNav"] li a {
          min-height:40px;
          padding:8px 11px;
          margin:1px 0;
          border:1px solid transparent;
          border-radius:10px;
          color:#9aafc1;
          transition:background .16s ease,border .16s ease,color .16s ease;
        }
        [data-testid="stSidebarNav"] li a:hover {
          background:#122133;
          border-color:#20374c;
          color:#edf5fa;
        }
        [data-testid="stSidebarNav"] li a[aria-current="page"] {
          background:linear-gradient(100deg,rgba(37,156,125,.22),rgba(37,156,125,.08));
          border-color:rgba(53,212,154,.25);
          color:#c8fff0;
          box-shadow:inset 3px 0 0 var(--emerald);
        }
        [data-testid="stSidebarNav"] li a[aria-current="page"] p { color:#d5fff3; }
        .sidebar-note {
          margin:16px 5px 0;
          padding:12px 12px 11px;
          background:linear-gradient(135deg,#10251f,#10202a);
          border:1px solid #254339;
          border-radius:12px;
          color:#b8d7ce;
          font-size:9px;
          font-weight:750;
          letter-spacing:.85px;
        }
        .live-dot,.source-dot {
          display:inline-block;
          width:7px;
          height:7px;
          margin-right:7px;
          border-radius:50%;
          background:var(--emerald);
          box-shadow:0 0 10px rgba(53,212,154,.48);
          vertical-align:middle;
        }
        .sidebar-note-sub {
          padding:8px 0 0 14px;
          color:#839b9e;
          font-size:10px;
          font-weight:400;
          letter-spacing:0;
        }
        .sidebar-footer {
          color:#526a80;
          font-size:9px;
          line-height:1.65;
          margin:12px 9px 0;
        }
        .page-heading { padding:1px 0 0; }
        .page-kicker {
          color:var(--teal);
          font-size:9px;
          font-weight:800;
          letter-spacing:1.8px;
          line-height:1.4;
          text-transform:uppercase;
        }
        .page-heading h1.page-title {
          color:#f0f6fb;
          font-size:30px;
          font-weight:720;
          letter-spacing:-.8px;
          line-height:1.12;
          margin:5px 0 6px;
        }
        .page-subtitle {
          color:var(--muted);
          font-size:12px;
          line-height:1.55;
          margin:0;
          max-width:720px;
        }
        .control-label,.source-label {
          color:#71899e;
          font-size:8px;
          font-weight:800;
          letter-spacing:1.35px;
          margin:1px 0 5px;
        }
        [data-testid="stSelectbox"] [data-baseweb="select"] > div {
          min-height:39px;
          background:#101e2c;
          border-color:#2a4055;
          border-radius:10px;
          color:#e7f0f7;
        }
        [data-testid="stSelectbox"] [data-baseweb="select"] > div:hover {
          border-color:#3a776c;
        }
        .source-badge {
          display:inline-flex;
          align-items:center;
          min-height:28px;
          padding:5px 9px;
          border:1px solid #31574e;
          border-radius:999px;
          background:rgba(26,73,60,.35);
          color:#a9efda;
          font-size:8px;
          font-weight:800;
          letter-spacing:.75px;
          white-space:nowrap;
        }
        .source-badge .source-dot { width:6px;height:6px;margin-right:6px; }
        .source-uploaded { border-color:#315177;background:rgba(35,70,111,.3);color:#bfddff; }
        .source-uploaded .source-dot { background:var(--blue);box-shadow:0 0 10px rgba(99,169,255,.4); }
        .source-simulation { border-color:#31576d;background:rgba(29,77,101,.3);color:#bcecff; }
        .source-simulation .source-dot { background:var(--cyan);box-shadow:0 0 10px rgba(72,201,245,.4); }
        .source-unavailable { border-color:#59452c;background:rgba(97,69,35,.28);color:#f4d6a5; }
        .source-unavailable .source-dot { background:var(--amber);box-shadow:none; }
        .last-updated {
          color:#688096;
          font-size:8px;
          letter-spacing:1px;
          line-height:1.55;
          margin-top:7px;
        }
        .last-updated strong {
          color:#adbfce;
          font-size:10px;
          font-weight:600;
          letter-spacing:0;
        }
        .source-description {
          display:inline-block;
          color:#72899c;
          font-size:9px;
          line-height:1.4;
          margin:0 0 17px;
          padding:5px 9px;
          border-left:2px solid #2a715f;
          background:rgba(15,35,39,.48);
        }
        .metric-card {
          position:relative;
          overflow:hidden;
          height:100%;
          min-height:126px;
          padding:15px 16px 13px;
          border:1px solid rgba(61,86,108,.53);
          border-radius:15px;
          background:
            radial-gradient(ellipse at 100% 0%,rgba(61,139,145,.1),transparent 45%),
            linear-gradient(145deg,#142335 0%,#101b29 100%);
          box-shadow:0 12px 25px rgba(0,0,0,.17),inset 0 1px 0 rgba(255,255,255,.025);
        }
        .metric-card:after {
          position:absolute;
          top:0;
          left:15px;
          width:38px;
          height:2px;
          background:linear-gradient(90deg,var(--teal),transparent);
          content:"";
        }
        .metric-card-top {
          display:flex;
          align-items:center;
          justify-content:space-between;
          gap:8px;
        }
        .metric-label {
          color:#91a6b8;
          font-size:8px;
          font-weight:800;
          letter-spacing:1.15px;
          line-height:1.4;
        }
        .metric-icon {
          display:grid;
          width:29px;
          height:29px;
          flex:none;
          place-items:center;
          border:1px solid rgba(60,185,158,.23);
          border-radius:9px;
          background:rgba(45,212,191,.08);
          color:var(--teal);
        }
        .metric-icon svg {
          width:16px;
          height:16px;
          fill:none;
          stroke:currentColor;
          stroke-linecap:round;
          stroke-linejoin:round;
          stroke-width:1.65;
        }
        .metric-value {
          color:#f4f8fc;
          font-size:29px;
          font-weight:720;
          letter-spacing:-1px;
          line-height:1.1;
          margin:13px 0 4px;
        }
        .metric-unit {
          color:#98adbe;
          font-size:12px;
          font-weight:500;
          letter-spacing:0;
          margin-left:5px;
        }
        .metric-foot {
          color:#73899c;
          font-size:9px;
          line-height:1.45;
          min-height:14px;
        }
        .metric-progress {
          height:3px;
          overflow:hidden;
          margin-top:11px;
          border-radius:9px;
          background:#223447;
        }
        .metric-progress span {
          display:block;
          height:100%;
          border-radius:9px;
          background:linear-gradient(90deg,var(--emerald),var(--cyan));
          box-shadow:0 0 9px rgba(45,212,191,.35);
        }
        .section-heading-wrap { margin:0 0 12px; }
        .panel-eyebrow {
          color:#4bbfa6;
          font-size:8px;
          font-weight:800;
          letter-spacing:1.35px;
          margin-bottom:4px;
        }
        .section-heading {
          color:#e9f1f7;
          font-size:14px;
          font-weight:700;
          letter-spacing:-.2px;
          line-height:1.35;
          margin:0 0 3px;
        }
        .section-caption {
          color:#8398aa;
          font-size:10px;
          line-height:1.45;
          margin:0;
        }
        div[data-testid="stVerticalBlock"][class*="st-key-voltwise-panel-"] {
          border:1px solid rgba(48,70,91,.82)!important;
          border-radius:16px;
          background:
            linear-gradient(145deg,rgba(21,35,51,.97),rgba(15,26,39,.97));
          box-shadow:0 12px 28px rgba(0,0,0,.14),inset 0 1px 0 rgba(255,255,255,.025);
          padding:16px 17px;
        }
        .st-key-voltwise-panel-dashboard-4 { min-height:390px; }
        .condition-value {
          display:inline-flex;
          align-items:center;
          min-height:31px;
          margin:2px 0 14px;
          padding:6px 11px;
          border:1px solid #2f6556;
          border-radius:9px;
          background:rgba(24,78,59,.28);
          color:#b6f1dc;
          font-size:12px;
          font-weight:700;
        }
        .identity-label {
          color:#71899d;
          font-size:8px;
          font-weight:800;
          letter-spacing:1px;
          margin:5px 0 4px;
        }
        .identity-value {
          color:#ced9e3;
          font-size:10px;
          overflow-wrap:anywhere;
        }
        .prediction-pill {
          display:inline-flex;
          align-items:center;
          padding:6px 9px;
          border:1px solid #275c4c;
          border-radius:8px;
          background:#10251f;
          color:#a8ebd3;
          font-size:10px;
          font-weight:700;
        }
        .rail-divider {
          height:1px;
          margin:13px 0;
          background:linear-gradient(90deg,#2c4054,transparent);
        }
        .chart-legend-note {
          color:#8498a9;
          font-size:9px;
          margin:0 2px 2px;
        }
        .legend-mark {
          display:inline-block;
          width:8px;
          height:8px;
          margin:0 5px 0 11px;
          border-radius:50%;
          vertical-align:middle;
        }
        .history-mark { background:var(--blue); }
        .prediction-mark { background:var(--teal); }
        .empty-state {
          background:linear-gradient(140deg,#111e2c,#101a27);
          border:1px dashed #2d4357;
          border-radius:12px;
          color:#bdcad5;
          font-size:10px;
          line-height:1.55;
          padding:13px;
        }
        .empty-title {
          color:#dfeaf1;
          font-size:11px;
          font-weight:700;
          margin-bottom:4px;
        }
        .empty-description { color:#8ca0b2; }
        .event-row {
          display:flex;
          align-items:flex-start;
          gap:10px;
          padding:10px 0;
          border-bottom:1px solid rgba(44,63,82,.65);
        }
        .event-row:last-child { border-bottom:0; }
        .event-severity {
          min-width:60px;
          padding:4px 6px;
          border-radius:6px;
          background:#172a38;
          color:#9eb4c6;
          font-size:7px;
          font-weight:800;
          letter-spacing:.75px;
          text-align:center;
        }
        .event-severity.critical { background:#3a2026;color:#ffabae; }
        .event-severity.warning { background:#382d1c;color:#f1cf8d; }
        .event-severity.info { background:#17323a;color:#9be2e2; }
        .event-copy { flex:1; }
        .event-title { color:#dce7ef;font-size:10px;font-weight:650; }
        .event-details { color:#8196a9;font-size:9px;line-height:1.45;margin-top:3px; }
        .event-time { color:#667f94;font-size:8px;white-space:nowrap; }
        div[data-testid="stMetric"] {
          background:linear-gradient(145deg,#132233,#101b28);
          border:1px solid #2a3d50;
          border-radius:12px;
          padding:12px 14px;
          box-shadow:0 8px 18px rgba(0,0,0,.12);
        }
        div[data-testid="stMetric"] label,
        div[data-testid="stMetric"] [data-testid="stMetricLabel"] {
          color:#8fa4b6;
          font-size:9px;
          font-weight:650;
        }
        div[data-testid="stMetric"] [data-testid="stMetricValue"] {
          color:#f0f6fb;
          font-size:21px;
          font-weight:700;
        }
        [data-testid="stAlert"] {
          border-radius:11px;
          border:1px solid #2c4357;
          background:#132131;
        }
        .stTextInput input,.stNumberInput input,.stDateInput input,.stTimeInput input,
        [data-baseweb="input"] > div {
          background:#101d2a;
          border-color:#2b4054;
          border-radius:9px;
          color:#e7f0f7;
        }
        [data-baseweb="select"] > div {
          background:#101d2a;
          border-color:#2b4054;
          color:#e7f0f7;
        }
        .stButton > button,[data-testid="stDownloadButton"] button {
          min-height:38px;
          border:1px solid #31516a;
          border-radius:9px;
          background:linear-gradient(120deg,#153f3d,#16374b);
          color:#dffbf3;
          font-weight:650;
          transition:all .16s ease;
        }
        .stButton > button:hover,[data-testid="stDownloadButton"] button:hover {
          border-color:#38ad91;
          background:linear-gradient(120deg,#1b574b,#19465c);
          color:#fff;
        }
        [data-testid="stDataFrame"],[data-testid="stTable"] {
          border:1px solid #263b50;
          border-radius:10px;
          overflow:hidden;
        }
        [data-testid="stPlotlyChart"] {
          border-radius:11px;
          overflow:hidden;
        }
        .js-plotly-plot .plotly .modebar { background:rgba(14,24,36,.72)!important; }
        hr { border-color:#24364a; }
        .stTabs [data-baseweb="tab"] {
          color:#8da2b5;
          font-size:10px;
          font-weight:650;
        }
        .stTabs [aria-selected="true"] { color:#9cebd4!important; }
        @media (max-width:1100px) {
          [data-testid="stMainBlockContainer"] { padding-left:1.2rem;padding-right:1.2rem; }
          .page-heading h1.page-title { font-size:26px; }
          .metric-value { font-size:25px; }
        }
        @media (max-width:760px) {
          [data-testid="stMainBlockContainer"] { padding:1rem .9rem 2rem; }
          .page-heading h1.page-title { font-size:23px; }
          .page-subtitle { font-size:11px; }
          .metric-card { min-height:112px;padding:12px; }
          .metric-value { font-size:22px;margin-top:10px; }
          div[data-testid="stVerticalBlock"][class*="st-key-voltwise-panel-"] {
            border-radius:13px;
            padding:13px;
          }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
