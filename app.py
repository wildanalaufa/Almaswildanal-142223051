import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard Survei Minat Membaca",
    page_icon="📚",
    layout="wide",
)

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("data.csv")
    df.columns = [
        "Timestamp",
        "Nama",
        "Jurusan",
        "Suka_Membaca",
        "Frekuensi",
        "Durasi",
        "Jenis_Buku",
        "Pengetahuan",
        "Kendala",
        "Saran",
    ]
    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
    return df

df = load_data()

# ── Header ────────────────────────────────────────────────────────────────────
st.title("📚 Dashboard Survei Minat Membaca Buku")
st.markdown(
    "Visualisasi hasil survei minat membaca mahasiswa/pelajar — **{} responden**".format(len(df))
)
st.divider()

# ── KPI row ───────────────────────────────────────────────────────────────────
total = len(df)
suka_pct = round(df["Suka_Membaca"].isin(["Suka", "Sangat suka"]).sum() / total * 100)
setuju_pct = round(df["Pengetahuan"].isin(["Setuju", "Sangat setuju"]).sum() / total * 100)
rutin_pct = round(df["Frekuensi"].isin(["Setiap hari", "3–4 kali seminggu"]).sum() / total * 100)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Responden", total)
k2.metric("Suka / Sangat Suka Membaca", f"{suka_pct}%")
k3.metric("Setuju Membaca ↑ Pengetahuan", f"{setuju_pct}%")
k4.metric("Membaca Rutin (≥3×/minggu)", f"{rutin_pct}%")

st.divider()

# ── Row 1 : Sikap & Frekuensi ─────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("Apakah Anda menyukai membaca buku?")
    order_suka = ["Sangat suka", "Suka", "Biasa  saja", "Kurang suka"]
    vc = df["Suka_Membaca"].value_counts().reindex(order_suka).dropna().reset_index()
    vc.columns = ["Jawaban", "Jumlah"]
    fig = px.pie(
        vc,
        names="Jawaban",
        values="Jumlah",
        color_discrete_sequence=px.colors.sequential.Blues_r,
        hole=0.45,
    )
    fig.update_traces(textinfo="percent+label")
    fig.update_layout(showlegend=False, margin=dict(t=20, b=20))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Seberapa sering membaca dalam seminggu?")
    order_freq = ["Setiap hari", "3–4 kali seminggu", "1–2 kali seminggu", "Jarang membaca"]
    vc2 = df["Frekuensi"].value_counts().reindex(order_freq).dropna().reset_index()
    vc2.columns = ["Frekuensi", "Jumlah"]
    fig2 = px.bar(
        vc2,
        x="Frekuensi",
        y="Jumlah",
        color="Jumlah",
        color_continuous_scale="Blues",
        text="Jumlah",
    )
    fig2.update_traces(textposition="outside")
    fig2.update_layout(coloraxis_showscale=False, margin=dict(t=20, b=20), yaxis_title="")
    st.plotly_chart(fig2, use_container_width=True)

# ── Row 2 : Durasi & Persepsi ─────────────────────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.subheader("Berapa lama biasanya membaca?")
    order_dur = ["Kurang dari 15 menit", "15–30 menit", "30–60 menit", "Lebih dari 1 jam"]
    vc3 = df["Durasi"].value_counts().reindex(order_dur).dropna().reset_index()
    vc3.columns = ["Durasi", "Jumlah"]
    fig3 = px.bar(
        vc3,
        x="Jumlah",
        y="Durasi",
        orientation="h",
        color="Jumlah",
        color_continuous_scale="Teal",
        text="Jumlah",
    )
    fig3.update_traces(textposition="outside")
    fig3.update_layout(coloraxis_showscale=False, margin=dict(t=20, b=20), xaxis_title="")
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.subheader("Apakah membaca meningkatkan pengetahuan?")
    vc4 = df["Pengetahuan"].value_counts().reset_index()
    vc4.columns = ["Jawaban", "Jumlah"]
    fig4 = px.pie(
        vc4,
        names="Jawaban",
        values="Jumlah",
        color_discrete_sequence=["#1f77b4", "#aec7e8", "#d62728"],
        hole=0.45,
    )
    fig4.update_traces(textinfo="percent+label")
    fig4.update_layout(showlegend=False, margin=dict(t=20, b=20))
    st.plotly_chart(fig4, use_container_width=True)

st.divider()

# ── Jenis buku (multi-select) ─────────────────────────────────────────────────
st.subheader("📖 Jenis Buku yang Sering Dibaca")

buku_counter: Counter = Counter()
for val in df["Jenis_Buku"].dropna():
    for item in val.split(","):
        item = item.strip().rstrip(",").strip()
        if item:
            buku_counter[item] += 1

buku_df = (
    pd.DataFrame(buku_counter.items(), columns=["Jenis Buku", "Jumlah"])
    .sort_values("Jumlah", ascending=True)
)

fig5 = px.bar(
    buku_df,
    x="Jumlah",
    y="Jenis Buku",
    orientation="h",
    color="Jumlah",
    color_continuous_scale="Viridis",
    text="Jumlah",
)
fig5.update_traces(textposition="outside")
fig5.update_layout(coloraxis_showscale=False, margin=dict(t=20, b=40), height=350)
st.plotly_chart(fig5, use_container_width=True)

st.divider()

# ── Kendala (multi-select) ────────────────────────────────────────────────────
st.subheader("⚠️ Kendala yang Membuat Jarang Membaca")

kendala_counter: Counter = Counter()
for val in df["Kendala"].dropna():
    for item in val.split(","):
        item = item.strip()
        if item:
            kendala_counter[item] += 1

kendala_df = (
    pd.DataFrame(kendala_counter.items(), columns=["Kendala", "Jumlah"])
    .sort_values("Jumlah", ascending=False)
)

fig6 = px.bar(
    kendala_df,
    x="Kendala",
    y="Jumlah",
    color="Jumlah",
    color_continuous_scale="Reds",
    text="Jumlah",
)
fig6.update_traces(textposition="outside")
fig6.update_layout(
    coloraxis_showscale=False,
    margin=dict(t=20, b=120),
    xaxis_tickangle=-20,
    yaxis_title="",
)
st.plotly_chart(fig6, use_container_width=True)

st.divider()

# ── Saran / Open-ended ────────────────────────────────────────────────────────
st.subheader("💬 Saran Meningkatkan Minat Membaca (Jawaban Terbuka)")
saran_list = df["Saran"].dropna().tolist()
for i, s in enumerate(saran_list, 1):
    st.markdown(f"**{i}.** {s}")

st.divider()

# ── Data mentah ───────────────────────────────────────────────────────────────
with st.expander("🗂️ Lihat Data Mentah"):
    st.dataframe(df, use_container_width=True)

st.caption("Dashboard dibuat oleh Almas Wildan — Data Survei Minat Membaca Buku 2026")
