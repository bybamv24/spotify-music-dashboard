import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Spotify Music Insights",
    page_icon="assets/spotify_logo.svg",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Spotify-inspired dark theme
BG = "#0B0F0E"
PANEL = "#121A17"
PANEL_ALT = "#17211D"
GREEN = "#1ED760"
TEXT = "#F5F7F6"
MUTED = "#A7B2AC"
GRID = "#29352F"

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
    }}
    .stApp {{
        background: radial-gradient(ellipse at top left, #14231A 0%, {BG} 42%);
        color: {TEXT};
    }}
    .block-container {{
        max-width: 1500px;
        padding-top: 4.5rem;
        padding-bottom: 3rem;
    }}
    h1, h2, h3, p, label, .stMarkdown {{
        color: {TEXT};
    }}
    h1 {{
        font-weight: 800;
        letter-spacing: -1.2px;
        margin-bottom: .15rem;
    }}
    h2, h3 {{
        font-weight: 700;
        letter-spacing: -.35px;
    }}
    [data-testid="stCaptionContainer"] p {{
        color: {MUTED};
    }}

    /* Sidebar */
    [data-testid="stSidebar"] {{
        background: #0E1511;
        border-right: 1px solid #243129;
    }}
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {{
        color: {GREEN};
    }}
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p {{
        color: #D8E0DB !important;
    }}
    [data-testid="stFileUploader"] section {{
        background: {PANEL};
        border: 1px dashed #3C5946;
        border-radius: 12px;
    }}

    /* Inputs */
    .stMultiSelect [data-baseweb="select"],
    .stSelectbox [data-baseweb="select"] > div {{
        background: {PANEL};
        border-color: #34443A;
    }}
    div[data-baseweb="slider"] > div > div {{
        background: {GREEN};
    }}
    [data-testid="stExpander"] {{
        background: rgba(18, 26, 23, .88);
        border: 1px solid #26372D;
        border-radius: 14px;
    }}

    /* KPI cards */
    .kpi-card {{
        background: linear-gradient(145deg, #19251E 0%, #111915 100%);
        border: 1px solid #2B3C31;
        border-radius: 16px;
        padding: 20px 21px;
        min-height: 122px;
        box-shadow: 0 8px 24px rgba(0,0,0,.16);
    }}
    .kpi-label {{
        color: {MUTED};
        font-size:  .82rem;
        font-weight: 600;
        margin-bottom: 12px;
    }}
    .kpi-value {{
        color: {TEXT};
        font-size: 1.8rem;
        font-weight: 800;
        letter-spacing: -.8px;
        line-height: 1.15;
    }}
    .kpi-accent {{
        color: {GREEN};
    }}
    [data-testid="stMainBlockContainer"] {{
        padding-top: 1rem;
    }}
    .hero-title {{
        color: #F5F7F6;
        font-size: clamp(2.2rem, 4vw, 3.6rem);
        font-weight: 800;
        letter-spacing: -2px;
        line-height: 1.04;
        margin: 8px 0 14px 0;
    }}
    .hero-title span {{ color: #1ED760; }}
    .hero-subtitle {{
        color: #A7B2AC;
        font-size: 1.02rem;
        line-height: 1.65;
        max-width: 620px;
    }}
    .section-kicker {{
        color: {GREEN};
        font-size: .76rem;
        font-weight: 700;
        letter-spacing: 1.4px;
        text-transform: uppercase;
        margin-bottom: 4px;
    }}
    .section-note {{
        color: {MUTED};
        font-size: .88rem;
        margin-top: -8px;
        margin-bottom: 12px;
    }}
    div[data-testid="stDataFrame"] {{
        border: 1px solid #29382F;
        border-radius: 12px;
        overflow: hidden;
    }}
    .stDownloadButton button {{
        background: {GREEN};
        color: #07110A;
        border: 0;
        border-radius: 999px;
        font-weight: 700;
    }}
    .stDownloadButton button:hover {{
        background: #35E875;
        color: #07110A;
        border: 0;
    }}
    hr {{
        border-color: #26352C;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

hero_text, hero_art = st.columns([1.65, 1], vertical_alignment="center", gap="large")
with hero_text:
    st.markdown('<div class="section-kicker">YOUR MUSIC DATA, VISUALLY EXPLORED</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-title">Spotify Music<br><span>Insights Dashboard</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-subtitle">Discover popular tracks, leading artists, '
        'genre trends, and the audio features behind the music.</div>',
        unsafe_allow_html=True,
    )
with hero_art:
    st.image("assets/music_header_art.svg", use_container_width=True)

@st.cache_data
def load_data(file):
    path = Path("data/dataset.csv")
    if file is not None:
        data = pd.read_csv(file)
    elif path.exists():
        data = pd.read_csv(path)
    else:
        return None, None

    data.columns = [str(column).strip().lower() for column in data.columns]
    data = data.rename(columns={"track_genre": "genre", "track_name": "track"})

    required = [
        "track", "artists", "popularity", "duration_ms", "danceability",
        "energy", "loudness", "speechiness", "acousticness",
        "instrumentalness", "liveness", "valence", "tempo", "genre",
    ]
    missing = [column for column in required if column not in data.columns]
    if missing:
        return None, "Missing columns: " + ", ".join(missing)

    before = len(data)
    duplicates = int(data.duplicated().sum())
    data = data.drop_duplicates().copy()

    numeric_columns = [
        "popularity", "duration_ms", "danceability", "energy", "loudness",
        "speechiness", "acousticness", "instrumentalness", "liveness",
        "valence", "tempo",
    ]
    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    missing_count = int(data[required].isna().sum().sum())
    data = data.dropna(subset=required).copy()
    data["duration_min"] = data["duration_ms"] / 60000

    audit_info = {
        "original": before,
        "duplicates": duplicates,
        "cleaned": len(data),
        "missing": missing_count,
    }
    return data, audit_info


with st.sidebar:
    brand_col, name_col = st.columns([0.22, 0.78], vertical_alignment="center", gap="small")
    with brand_col:
        st.image("assets/spotify_logo.svg", width=34)
    with name_col:
        st.markdown(
            "<div style='font-size:1.12rem;font-weight:800;line-height:1.2;color:#F5F7F6;'>Spotify</div>"
            "<div style='font-size:.72rem;color:#A7B2AC;'>MUSIC INSIGHTS</div>",
            unsafe_allow_html=True,
        )
    st.markdown("### 🎛️ Controls")
    st.caption("Upload your dataset and adjust the dashboard.")
    uploaded = st.file_uploader("Upload Spotify CSV", type=["csv"])

df, audit = load_data(uploaded)

if isinstance(audit, str):
    st.error(audit)
    st.stop()

if df is None:
    st.info("Upload the Spotify Tracks CSV, or save it as `data/dataset.csv` to get started.")
    st.stop()

with st.sidebar:
    st.divider()
    st.markdown("### Filter your tracks")
    genres = sorted(df["genre"].astype(str).unique())
    chosen = st.multiselect(
        "Genres",
        genres,
        default=genres[:min(8, len(genres))],
    )
    popularity_range = st.slider("Popularity", 0, 100, (0, 100))
    energy_range = st.slider("Energy", 0.0, 1.0, (0.0, 1.0), step=0.05)
    st.caption("All charts and summary metrics update with these filters.")

filtered = df[
    df.genre.astype(str).isin(chosen)
    & df.popularity.between(*popularity_range)
    & df.energy.between(*energy_range)
]

if filtered.empty:
    st.warning("No tracks match these filters. Try widening your filter selections.")
    st.stop()

# KPI cards
st.markdown('<div class="section-kicker">Dashboard overview</div>', unsafe_allow_html=True)
kpis = [
    ("Tracks analyzed", f"{len(filtered):,}", "Filtered tracks"),
    ("Average popularity", f"{filtered.popularity.mean():.1f}<span class='kpi-accent'>/100</span>", "Popularity score"),
    ("Average energy", f"{filtered.energy.mean():.2f}", "Energy level"),
    ("Average duration", f"{filtered.duration_min.mean():.2f} min", "Track length"),
]
columns = st.columns(4, gap="medium")
for column, (label, value, helper) in zip(columns, kpis):
    with column:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
                <div style="color:{MUTED};font-size:.75rem;margin-top:9px;">{helper}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.write("")
with st.expander("🎯 Analytical questions"):
    st.write("1. Which selected genres have the highest average track popularity?")
    st.write("2. How are danceability and energy related?")
    st.write("3. What does the distribution of track popularity look like?")
    st.write("4. Which numerical audio features have the strongest correlations?")

# Shared Plotly dark styling
def style_chart(fig, height=420, show_legend=None):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(18,26,23,0.72)",
        font=dict(family="Inter, sans-serif", color=TEXT, size=12),
        title_font=dict(size=16, color=TEXT),
        margin=dict(l=18, r=18, t=35, b=18),
        xaxis=dict(
            gridcolor=GRID,
            zerolinecolor=GRID,
            linecolor=GRID,
            title_font=dict(color=MUTED),
            tickfont=dict(color=MUTED),
        ),
        yaxis=dict(
            gridcolor=GRID,
            zerolinecolor=GRID,
            linecolor=GRID,
            title_font=dict(color=MUTED),
            tickfont=dict(color=MUTED),
        ),
        coloraxis_colorbar=dict(
            tickfont=dict(color=MUTED),
            title_font=dict(color=MUTED),
        ),
    )
    if show_legend is not None:
        fig.update_layout(showlegend=show_legend)
    return fig


st.write("")
st.markdown('<div class="section-kicker">Explore the music</div>', unsafe_allow_html=True)
left, right = st.columns(2, gap="large")

with left:
    st.subheader("1. Average Popularity by Genre")
    genre_popularity = (
        filtered.groupby("genre", as_index=False)["popularity"]
        .mean()
        .sort_values("popularity")
    )
    fig = px.bar(
        genre_popularity,
        x="popularity",
        y="genre",
        orientation="h",
        text_auto=".1f",
        labels={
            "popularity": "Average popularity (0–100)",
            "genre": "Genre",
        },
        color="popularity",
        color_continuous_scale=["#245C3A", GREEN],
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig = style_chart(fig, 440)
    fig.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Genre is categorical and popularity is numerical, so a sorted horizontal bar chart supports category comparison. Longer bars indicate higher average popularity.")

with right:
    st.subheader("2. Danceability vs. Energy")
    sample = filtered.sample(min(5000, len(filtered)), random_state=7)
    fig = px.scatter(
        sample,
        x="danceability",
        y="energy",
        color="genre",
        hover_data=["track", "artists", "popularity"],
        labels={
            "danceability": "Danceability (0–1)",
            "energy": "Energy (0–1)",
        },
        color_discrete_sequence=px.colors.qualitative.Safe,
        opacity=0.72,
    )
    fig.update_traces(marker=dict(size=6))
    fig = style_chart(fig, 440)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Both variables are numerical, so a scatter plot shows their relationship, clusters, and unusual observations. Each point represents a track.")

left, right = st.columns(2, gap="large")

with left:
    st.subheader("3. Popularity Distribution")
    fig = px.histogram(
        filtered,
        x="popularity",
        nbins=25,
        marginal="box",
        labels={
            "popularity": "Popularity score (0–100)",
            "count": "Track count",
        },
        color_discrete_sequence=[GREEN],
    )
    fig.update_traces(marker_line_color="#0B0F0E", marker_line_width=1)
    fig = style_chart(fig, 410, show_legend=False)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Popularity is numerical, so a histogram shows its frequency distribution and spread. The box plot adds a compact view of the median and potential outliers.")

with right:
    st.subheader("4. Track Duration Distribution")
    fig = px.histogram(
        filtered,
        x="duration_min",
        nbins=30,
        labels={
            "duration_min": "Duration (minutes)",
            "count": "Track count",
        },
        color_discrete_sequence=["#1DB954"],
    )
    fig.update_traces(marker_line_color="#0B0F0E", marker_line_width=1)
    fig = style_chart(fig, 410, show_legend=False)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Duration is numerical, so a histogram shows how track lengths are distributed across the selected records.")

st.write("")
st.subheader("5. Audio Feature Correlation Heatmap")
st.caption("Numerical audio features only. Correlation describes association, not causation.")
correlation_columns = [
    "popularity", "danceability", "energy", "loudness", "speechiness",
    "acousticness", "instrumentalness", "liveness", "valence", "tempo",
    "duration_ms",
]
correlation = filtered[correlation_columns].corr(numeric_only=True)
fig = px.imshow(
    correlation,
    text_auto=".2f",
    aspect="auto",
    zmin=-1,
    zmax=1,
    origin="lower",
    color_continuous_scale=["#2166AC", "#F7F7F7", "#B2182B"],
    labels={"color": "Correlation (r)"},
)
fig = style_chart(fig, 650)
fig.update_layout(
    xaxis=dict(side="bottom", tickangle=-35, gridcolor=GRID),
    yaxis=dict(gridcolor=GRID),
)
st.plotly_chart(fig, use_container_width=True)

st.write("")

st.write("")
st.markdown('<div class="section-kicker">THE PEOPLE AND TRACKS BEHIND THE NUMBERS</div>', unsafe_allow_html=True)
st.subheader("Top Tracks & Artists")
st.caption("These rankings are calculated from the currently selected filters. Popularity is the dataset score, not a live Spotify chart ranking.")

top_tracks_col, top_artists_col = st.columns(2, gap="large")

with top_tracks_col:
    st.markdown("#### 🔥 Top 10 Tracks")
    top_tracks = (
        filtered.groupby(["track", "artists"], as_index=False)
        .agg(
            popularity=("popularity", "mean"),
            genre=("genre", lambda values: values.mode().iloc[0] if not values.mode().empty else ""),
        )
        .sort_values(["popularity", "track"], ascending=[False, True])
        .head(10)
        .rename(columns={
            "track": "Track",
            "artists": "Artist(s)",
            "popularity": "Popularity",
            "genre": "Genre",
        })
    )
    top_tracks["Popularity"] = top_tracks["Popularity"].round(1)
    st.dataframe(top_tracks, use_container_width=True, hide_index=True)

with top_artists_col:
    st.markdown("#### 🎤 Top 10 Artists")
    # The dataset may store one artist or a list of collaborating artists.
    import ast

    def extract_artists(value):
        if pd.isna(value):
            return []
        raw = str(value).strip()
        try:
            parsed = ast.literal_eval(raw)
            if isinstance(parsed, list):
                return [str(name).strip() for name in parsed if str(name).strip()]
            if isinstance(parsed, str):
                return [parsed.strip()] if parsed.strip() else []
        except (ValueError, SyntaxError):
            pass
        return [name.strip().strip("'").strip('"') for name in raw.split(",") if name.strip()]

    artist_rows = filtered[["artists", "popularity"]].copy()
    artist_rows["artist_name"] = artist_rows["artists"].apply(extract_artists)
    artist_rows = artist_rows.explode("artist_name").dropna(subset=["artist_name"])
    top_artists = (
        artist_rows.groupby("artist_name", as_index=False)
        .agg(
            tracks=("popularity", "size"),
            avg_popularity=("popularity", "mean"),
        )
        .sort_values(["tracks", "avg_popularity"], ascending=[False, False])
        .head(10)
        .rename(columns={
            "artist_name": "Artist",
            "tracks": "Tracks in selection",
            "avg_popularity": "Avg. popularity",
        })
    )
    top_artists["Avg. popularity"] = top_artists["Avg. popularity"].round(1)
    st.dataframe(top_artists, use_container_width=True, hide_index=True)

st.subheader("Genre Summary")
summary = (
    filtered.groupby("genre")
    .agg(
        tracks=("track", "count"),
        avg_popularity=("popularity", "mean"),
        avg_danceability=("danceability", "mean"),
        avg_energy=("energy", "mean"),
        avg_duration_min=("duration_min", "mean"),
    )
    .reset_index()
    .sort_values("avg_popularity", ascending=False)
)
st.dataframe(summary.round(2), use_container_width=True, hide_index=True)

with st.expander("🧹 Data cleaning audit"):
    st.write(f"Original rows: {audit['original']:,}")
    st.write(f"Exact duplicate rows removed: {audit['duplicates']:,}")
    st.write(f"Rows after cleaning: {audit['cleaned']:,}")
    st.write(
        "Missing/invalid required-field values counted before removal: "
        f"{audit['missing']:,}"
    )
    st.write(
        "Numeric features were converted to numeric types; rows missing required "
        "fields were excluded."
    )
    st.write("Potential outliers are retained for investigation rather than automatically deleted.")
    st.markdown("**Numerical outlier inspection (1.5 × IQR rule)**")
    outlier_rows = []
    outlier_columns = [
        "popularity", "duration_ms", "danceability", "energy", "loudness",
        "speechiness", "acousticness", "instrumentalness", "liveness",
        "valence", "tempo",
    ]
    for column in outlier_columns:
        values = df[column].dropna()
        if values.empty:
            continue
        q1, q3 = values.quantile([0.25, 0.75])
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        flagged = int(((values < lower) | (values > upper)).sum())
        outlier_rows.append({
            "Feature": column,
            "Lower IQR fence": round(float(lower), 3),
            "Upper IQR fence": round(float(upper), 3),
            "Flagged values": flagged,
        })
    st.caption("IQR flags identify values for review; they do not prove that a value is erroneous.")
    st.dataframe(pd.DataFrame(outlier_rows), use_container_width=True, hide_index=True)

with st.expander("🔎 Data preview"):
    st.dataframe(filtered.head(100), use_container_width=True, hide_index=True)
    st.download_button(
        "⬇️ Download filtered CSV",
        filtered.to_csv(index=False).encode("utf-8"),
        "spotify_filtered.csv",
        "text/csv",
    )

st.divider()
st.caption("Student project • Spotify Tracks Dataset • Streamlit + Pandas + Plotly")
