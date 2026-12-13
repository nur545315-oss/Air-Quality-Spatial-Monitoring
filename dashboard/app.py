import json
import pandas as pd
import geopandas as gpd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output, State, no_update

# 1. LOAD DATA HASIL PREPROCESSING
df = pd.read_csv("data/processed/ispu_jakarta_clean.csv")
df["tanggal"] = pd.to_datetime(df["tanggal"])
df["tahun"] = df["tanggal"].dt.year
df["bulan"] = df["tanggal"].dt.to_period("M").astype(str)

peta_wilayah = gpd.read_file("data/processed/hasil_analisis.geojson").to_crs("EPSG:4326")
geojson_dki = json.loads(peta_wilayah.to_json())

daftar_wilayah = sorted(df["shapeName"].dropna().unique().tolist())
daftar_tahun = sorted(df["tahun"].unique().tolist())
center_jkt = dict(lat=-6.23, lon=106.84)

PALET_NEON = {
    "Kota Jakarta Pusat": "#38bdf8",
    "Kota Jakarta Utara": "#34d399",
    "Kota Jakarta Barat": "#fb7185",
    "Kota Jakarta Selatan": "#a78bfa",
    "Kota Jakarta Timur": "#fbbf24",
}

def get_status_ispu(nilai):
    if pd.isna(nilai):
        return "TIDAK ADA DATA", "#94a3b8", "rgba(148, 163, 184, 0.15)"
    if nilai <= 50:
        return "BAIK • SEHAT", "#34d399", "rgba(52, 211, 153, 0.16)"
    elif nilai <= 100:
        return "SEDANG • MODERAT", "#fbbf24", "rgba(251, 191, 36, 0.16)"
    else:
        return "TIDAK SEHAT • WASPADA", "#fb7185", "rgba(251, 113, 133, 0.18)"

def filter_data(wilayah_terpilih, tahun_terpilih):
    dff = df.copy()
    if wilayah_terpilih:
        dff = dff[dff["shapeName"].isin(wilayah_terpilih)]
    if tahun_terpilih:
        dff = dff[dff["tahun"].isin(tahun_terpilih)]
    return dff

# 2. INISIALISASI DASH
app = Dash(__name__)
app.title = "Air Quality Spatial Monitoring • Jakarta"
FONT_FAMILY = "'Plus Jakarta Sans', sans-serif"

app.layout = html.Div(
    style={"padding": "28px 36px"},
    children=[
        # Komponen Download (Tidak terlihat di layar)
        dcc.Download(id="download-csv"),
        dcc.Download(id="download-geojson"),
        dcc.Download(id="download-ringkasan"),

        html.Div(
            style={"maxWidth": "1420px", "margin": "0 auto"},
            children=[
                # TOP HERO BANNER
                html.Div(
                    style={
                        "background": "linear-gradient(135deg, rgba(30, 58, 138, 0.55) 0%, rgba(15, 23, 42, 0.85) 60%, rgba(6, 78, 59, 0.45) 100%)",
                        "border": "1px solid rgba(56, 189, 248, 0.25)",
                        "borderRadius": "24px",
                        "padding": "28px 34px",
                        "marginBottom": "22px",
                        "display": "flex",
                        "justifyContent": "space-between",
                        "alignItems": "center",
                        "flexWrap": "wrap",
                        "gap": "18px",
                        "boxShadow": "0 16px 40px rgba(2, 6, 23, 0.6)",
                    },
                    children=[
                        html.Div(
                            children=[
                                html.Div(
                                    style={"display": "flex", "alignItems": "center", "gap": "8px", "marginBottom": "8px"},
                                    children=[
                                        html.Span(style={"width": "8px", "height": "8px", "borderRadius": "50%", "backgroundColor": "#34d399", "boxShadow": "0 0 10px #34d399"}),
                                        html.Span("LIVE SPATIAL ANALYTICS • DKI JAKARTA", style={"fontSize": "11px", "fontWeight": "700", "letterSpacing": "1.2px", "color": "#7dd3fc"}),
                                    ],
                                ),
                                html.H1(
                                    "Air Quality Spatial Monitoring",
                                    style={"margin": "0 0 6px 0", "fontSize": "30px", "fontWeight": "800", "letterSpacing": "-0.6px", "color": "#ffffff"},
                                ),
                                html.P(
                                    "Pemetaan Interaktif Konsentrasi Partikulat (PM2.5 & PM10) pada Jaringan Sensor SPKU (2021–2025)",
                                    style={"margin": 0, "color": "#94a3b8", "fontSize": "14px"},
                                ),
                            ]
                        ),
                        html.Div(
                            style={"display": "flex", "gap": "12px", "flexWrap": "wrap"},
                            children=[
                                html.Div(
                                    style={"backgroundColor": "rgba(15, 23, 42, 0.65)", "padding": "10px 16px", "borderRadius": "12px", "border": "1px solid rgba(148,163,184,0.18)", "fontSize": "12px"},
                                    children=[html.Div("CRS SPASIAL", style={"color": "#64748b", "fontSize": "10px", "fontWeight": "700"}), html.Strong("EPSG:4326 (WGS 84)", style={"color": "#38bdf8"})],
                                ),
                                html.Div(
                                    style={"backgroundColor": "rgba(15, 23, 42, 0.65)", "padding": "10px 16px", "borderRadius": "12px", "border": "1px solid rgba(148,163,184,0.18)", "fontSize": "12px"},
                                    children=[html.Div("SUMBER DATA", style={"color": "#64748b", "fontSize": "10px", "fontWeight": "700"}), html.Strong("ISPU DLH DKI & GeoBoundaries", style={"color": "#e2e8f0"})],
                                ),
                            ],
                        ),
                    ],
                ),

                # BARIS FILTER & EKSPOR DATA
                html.Div(
                    className="glass-card",
                    style={"marginBottom": "20px", "display": "flex", "flexWrap": "wrap", "gap": "24px", "justifyContent": "space-between", "alignItems": "flex-end"},
                    children=[
                        html.Div(
                            style={"flex": "2", "minWidth": "300px"},
                            children=[
                                html.Label("FILTER WILAYAH ADMINISTRASI", style={"fontSize": "10px", "fontWeight": "700", "letterSpacing": "0.8px", "color": "#94a3b8", "display": "block", "marginBottom": "10px"}),
                                dcc.Checklist(
                                    id="filter-wilayah",
                                    options=[{"label": w.replace("Kota ", ""), "value": w} for w in daftar_wilayah],
                                    value=daftar_wilayah,
                                    className="pill-checklist",
                                ),
                            ],
                        ),
                        html.Div(
                            style={"flex": "1", "minWidth": "220px"},
                            children=[
                                html.Label("FILTER TAHUN OBSERVASI", style={"fontSize": "10px", "fontWeight": "700", "letterSpacing": "0.8px", "color": "#94a3b8", "display": "block", "marginBottom": "10px"}),
                                dcc.Checklist(
                                    id="filter-tahun",
                                    options=[{"label": str(t), "value": t} for t in daftar_tahun],
                                    value=daftar_tahun,
                                    className="pill-checklist",
                                ),
                            ],
                        ),
                        # PANEL TOMBOL UNDUH
                        html.Div(
                            style={"minWidth": "280px"},
                            children=[
                                html.Label("EKSPOR DATA TERFILTER", style={"fontSize": "10px", "fontWeight": "700", "letterSpacing": "0.8px", "color": "#94a3b8", "display": "block", "marginBottom": "10px"}),
                                html.Div(
                                    style={"display": "flex", "gap": "8px", "flexWrap": "wrap"},
                                    children=[
                                        html.Button("⬇ CSV", id="btn-csv", n_clicks=0, className="export-btn"),
                                        html.Button("⬇ GeoJSON", id="btn-geojson", n_clicks=0, className="export-btn"),
                                        html.Button("⬇ Ringkasan", id="btn-ringkasan", n_clicks=0, className="export-btn"),
                                    ],
                                ),
                            ],
                        ),
                    ],
                ),

                # BARIS 3 KPI UTAMA
                html.Div(
                    style={
                        "display": "grid",
                        "gridTemplateColumns": "repeat(auto-fit, minmax(280px, 1fr))",
                        "gap": "18px",
                        "marginBottom": "22px",
                    },
                    children=[
                        html.Div(
                            className="glass-card",
                            style={"display": "flex", "flexDirection": "column", "justifyContent": "space-between"},
                            children=[
                                html.Div(
                                    style={"display": "flex", "justifyContent": "space-between", "alignItems": "center"},
                                    children=[
                                        html.Span("RERATA INDEKS PM2.5", style={"fontSize": "11px", "fontWeight": "700", "letterSpacing": "0.8px", "color": "#94a3b8"}),
                                        html.Span(id="badge-pm25", style={"padding": "4px 10px", "borderRadius": "999px", "fontSize": "10px", "fontWeight": "700"}),
                                    ],
                                ),
                                html.H2(id="kpi-pm25", style={"margin": "14px 0", "fontSize": "42px", "fontWeight": "800", "color": "#ffffff", "letterSpacing": "-1px"}),
                                html.Div("Partikulat Halus ≤ 2.5 µm (Skala ISPU)", style={"fontSize": "12px", "color": "#64748b"}),
                            ],
                        ),
                        html.Div(
                            className="glass-card",
                            style={"display": "flex", "flexDirection": "column", "justifyContent": "space-between"},
                            children=[
                                html.Div(
                                    style={"display": "flex", "justifyContent": "space-between", "alignItems": "center"},
                                    children=[
                                        html.Span("RERATA INDEKS PM10", style={"fontSize": "11px", "fontWeight": "700", "letterSpacing": "0.8px", "color": "#94a3b8"}),
                                        html.Span(id="badge-pm10", style={"padding": "4px 10px", "borderRadius": "999px", "fontSize": "10px", "fontWeight": "700"}),
                                    ],
                                ),
                                html.H2(id="kpi-pm10", style={"margin": "14px 0", "fontSize": "42px", "fontWeight": "800", "color": "#ffffff", "letterSpacing": "-1px"}),
                                html.Div("Partikulat Kasar ≤ 10 µm (Skala ISPU)", style={"fontSize": "12px", "color": "#64748b"}),
                            ],
                        ),
                        html.Div(
                            className="glass-card",
                            style={"display": "flex", "flexDirection": "column", "justifyContent": "space-between"},
                            children=[
                                html.Div(
                                    style={"display": "flex", "justifyContent": "space-between", "alignItems": "center"},
                                    children=[
                                        html.Span("SENSOR SPKU AKTIF", style={"fontSize": "11px", "fontWeight": "700", "letterSpacing": "0.8px", "color": "#94a3b8"}),
                                        html.Span(id="kpi-obs", style={"padding": "4px 10px", "borderRadius": "999px", "fontSize": "10px", "fontWeight": "700", "backgroundColor": "rgba(56, 189, 248, 0.16)", "color": "#38bdf8"}),
                                    ],
                                ),
                                html.H2(id="kpi-sensor", style={"margin": "14px 0", "fontSize": "42px", "fontWeight": "800", "color": "#38bdf8", "letterSpacing": "-1px"}),
                                html.Div("Stasiun Pemantau Kualitas Udara Terintegrasi", style={"fontSize": "12px", "color": "#64748b"}),
                            ],
                        ),
                    ],
                ),

                # BARIS PETA DARK MATTER
                html.Div(
                    style={"display": "grid", "gridTemplateColumns": "repeat(auto-fit, minmax(540px, 1fr))", "gap": "20px", "marginBottom": "20px"},
                    children=[
                        html.Div(className="glass-card", children=[dcc.Graph(id="grafik-scatter-map", config={"displaylogo": False})]),
                        html.Div(className="glass-card", children=[dcc.Graph(id="grafik-choropleth", config={"displaylogo": False})]),
                    ],
                ),

                # BARIS GRAFIK TREN BULANAN
                html.Div(
                    className="glass-card",
                    style={"marginBottom": "20px"},
                    children=[dcc.Graph(id="grafik-line", config={"displaylogo": False})],
                ),

                # BARIS BOX PLOT & SCATTER KORELASI
                html.Div(
                    style={"display": "grid", "gridTemplateColumns": "repeat(auto-fit, minmax(540px, 1fr))", "gap": "20px", "marginBottom": "22px"},
                    children=[
                        html.Div(className="glass-card", children=[dcc.Graph(id="grafik-box", config={"displaylogo": False})]),
                        html.Div(className="glass-card", children=[dcc.Graph(id="grafik-scatter", config={"displaylogo": False})]),
                    ],
                ),

                # PANEL INSIGHT & BIAS DATA
                html.Div(
                    className="glass-card",
                    children=[
                        html.H3("Sintesis Insight & Evaluasi Bias Data", style={"margin": "0 0 14px 0", "fontSize": "16px", "fontWeight": "700", "color": "#f8fafc"}),
                        html.Div(
                            style={"display": "grid", "gridTemplateColumns": "repeat(auto-fit, minmax(320px, 1fr))", "gap": "18px"},
                            children=[
                                html.Div(
                                    style={"backgroundColor": "rgba(56, 189, 248, 0.06)", "padding": "16px 20px", "borderRadius": "14px", "border": "1px solid rgba(56, 189, 248, 0.18)"},
                                    children=[
                                        html.Div("Temuan Utama Analisis Spasial-Temporal", style={"fontWeight": "700", "fontSize": "13px", "color": "#38bdf8", "marginBottom": "8px"}),
                                        html.Ul(
                                            style={"margin": 0, "paddingLeft": "18px", "fontSize": "13px", "color": "#cbd5e1", "lineHeight": "1.65"},
                                            children=[
                                                html.Li("Konsentrasi PM2.5 tertinggi terkonsentrasi pada koridor industri dan lalu lintas padat di Jakarta Timur & Jakarta Utara."),
                                                html.Li("Siklus musiman berulang setiap tahun: lonjakan indeks terjadi pada musim kemarau (Juni–Oktober) dan melandai saat musim hujan."),
                                                html.Li("Korelasi positif kuat antara PM10 dan PM2.5 menunjukkan sumber emisi partikulat perkotaan yang saling berkaitan."),
                                            ],
                                        ),
                                    ],
                                ),
                                html.Div(
                                    style={"backgroundColor": "rgba(251, 191, 36, 0.06)", "padding": "16px 20px", "borderRadius": "14px", "border": "1px solid rgba(251, 191, 36, 0.2)"},
                                    children=[
                                        html.Div("Potensi Bias & Keterbatasan Dataset", style={"fontWeight": "700", "fontSize": "13px", "color": "#fbbf24", "marginBottom": "8px"}),
                                        html.Ul(
                                            style={"margin": 0, "paddingLeft": "18px", "fontSize": "13px", "color": "#cbd5e1", "lineHeight": "1.65"},
                                            children=[
                                                html.Li("Bias Kepadatan Titik: Tiap kota administrasi hanya diwakili 1 stasiun SPKU, sedangkan Kabupaten Kepulauan Seribu tidak memiliki sensor (NaN)."),
                                                html.Li("Data Sintetis Berlabel: Variabel suhu (°C) dan kelembapan (%) disimulasikan untuk kelengkapan analisis multivariat dan bukan pengukuran aktual."),
                                            ],
                                        ),
                                    ],
                                ),
                            ],
                        ),
                    ],
                ),
            ],
        )
    ],
)

# 3. CALLBACK UPDATE GRAFIK & KPI
@app.callback(
    [
        Output("kpi-pm25", "children"),
        Output("badge-pm25", "children"),
        Output("badge-pm25", "style"),
        Output("kpi-pm10", "children"),
        Output("badge-pm10", "children"),
        Output("badge-pm10", "style"),
        Output("kpi-sensor", "children"),
        Output("kpi-obs", "children"),
        Output("grafik-scatter-map", "figure"),
        Output("grafik-choropleth", "figure"),
        Output("grafik-line", "figure"),
        Output("grafik-box", "figure"),
        Output("grafik-scatter", "figure"),
    ],
    [Input("filter-wilayah", "value"), Input("filter-tahun", "value")],
)
def update_dashboard(wilayah_terpilih, tahun_terpilih):
    dff = filter_data(wilayah_terpilih, tahun_terpilih)

    val_pm25 = dff["pm25"].mean()
    val_pm10 = dff["pm10"].mean()
    n_sensor = dff["kode_stasiun"].nunique()
    n_obs = len(dff)

    txt_pm25 = f"{val_pm25:.2f}" if not pd.isna(val_pm25) else "0.00"
    txt_pm10 = f"{val_pm10:.2f}" if not pd.isna(val_pm10) else "0.00"

    label25, color25, bg25 = get_status_ispu(val_pm25)
    label10, color10, bg10 = get_status_ispu(val_pm10)

    style_badge25 = {"padding": "4px 10px", "borderRadius": "999px", "fontSize": "10px", "fontWeight": "700", "color": color25, "backgroundColor": bg25}
    style_badge10 = {"padding": "4px 10px", "borderRadius": "999px", "fontSize": "10px", "fontWeight": "700", "color": color10, "backgroundColor": bg10}

    ringkas_sensor = (
        dff.groupby(["kode_stasiun", "lokasi", "shapeName", "latitude", "longitude"], as_index=False)
        .agg(rerata_pm25=("pm25", "mean"), rerata_pm10=("pm10", "mean"), rerata_co=("co", "mean"))
    )
    fig1 = px.scatter_map(
        ringkas_sensor, lat="latitude", lon="longitude", size="rerata_pm25", color="rerata_pm25",
        hover_name="lokasi", hover_data={"shapeName": True, "rerata_pm10": ":.1f", "rerata_co": ":.1f"},
        color_continuous_scale="Plasma", size_max=28, zoom=9.8, center=center_jkt,
        map_style="carto-darkmatter", title="1. Sebaran Spasial & Rerata PM2.5 per SPKU"
    )

    agg_wil = dff.groupby(["shapeID", "shapeName"], as_index=False).agg(
        rerata_pm25=("pm25", "mean"), rerata_pm10=("pm10", "mean")
    )
    peta_dinamis = peta_wilayah[["shapeID", "shapeName", "geometry"]].merge(agg_wil, on=["shapeID", "shapeName"], how="left")
    fig2 = px.choropleth_map(
        peta_dinamis, geojson=geojson_dki, locations="shapeID", featureidkey="properties.shapeID",
        color="rerata_pm25", hover_name="shapeName", hover_data={"rerata_pm10": ":.1f"},
        color_continuous_scale="Plasma", opacity=0.75, zoom=9.6, center=center_jkt,
        map_style="carto-darkmatter", title="2. Choropleth Rerata PM2.5 per Wilayah"
    )

    tren = dff.groupby(["bulan", "shapeName"], as_index=False)["pm25"].mean()
    fig3 = px.line(
        tren, x="bulan", y="pm25", color="shapeName", markers=True,
        color_discrete_map=PALET_NEON, template="plotly_dark",
        labels={"bulan": "Periode Bulan", "pm25": "Rerata ISPU PM2.5", "shapeName": "Wilayah"},
        title="3. Tren Bulanan Konsentrasi PM2.5 Antarwilayah (2021–2025)"
    )

    fig4 = px.box(
        dff, x="shapeName", y="pm25", color="shapeName",
        color_discrete_map=PALET_NEON, template="plotly_dark",
        labels={"shapeName": "Wilayah Administrasi", "pm25": "ISPU PM2.5"},
        title="4. Distribusi Harian & Outlier PM2.5 per Wilayah"
    )
    fig4.update_layout(showlegend=False)

    sampel = dff.dropna(subset=["pm25", "pm10"]).sample(n=min(1000, len(dff)), random_state=42) if not dff.empty else dff
    fig5 = px.scatter(
        sampel, x="pm10", y="pm25", color="shapeName", size="suhu_sintetis_c", opacity=0.75,
        color_discrete_map=PALET_NEON, template="plotly_dark",
        labels={"pm10": "ISPU PM10", "pm25": "ISPU PM2.5", "shapeName": "Wilayah"},
        title="5. Korelasi PM10 vs PM2.5 (Ukuran = Suhu Sintetis °C)"
    )

    for f in [fig1, fig2, fig3, fig4, fig5]:
        f.update_layout(
            margin=dict(l=12, r=12, t=54, b=12),
            title_font=dict(size=15, color="#f8fafc", family=FONT_FAMILY),
            font=dict(family=FONT_FAMILY, size=12, color="#94a3b8"),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        f.update_xaxes(gridcolor="rgba(148, 163, 184, 0.12)", zerolinecolor="rgba(148, 163, 184, 0.15)")
        f.update_yaxes(gridcolor="rgba(148, 163, 184, 0.12)", zerolinecolor="rgba(148, 163, 184, 0.15)")

    return (
        txt_pm25, label25, style_badge25,
        txt_pm10, label10, style_badge10,
        f"{n_sensor} Stasiun", f"{n_obs:,} Observasi",
        fig1, fig2, fig3, fig4, fig5
    )

# 4. CALLBACK UNDUH CSV
@app.callback(
    Output("download-csv", "data"),
    Input("btn-csv", "n_clicks"),
    [State("filter-wilayah", "value"), State("filter-tahun", "value")],
    prevent_initial_call=True,
)
def export_csv(n_clicks, wilayah_terpilih, tahun_terpilih):
    dff = filter_data(wilayah_terpilih, tahun_terpilih)
    return dcc.send_data_frame(dff.to_csv, "ispu_jakarta_terfilter.csv", index=False)

# 5. CALLBACK UNDUH GEOJSON
@app.callback(
    Output("download-geojson", "data"),
    Input("btn-geojson", "n_clicks"),
    [State("filter-wilayah", "value"), State("filter-tahun", "value")],
    prevent_initial_call=True,
)
def export_geojson(n_clicks, wilayah_terpilih, tahun_terpilih):
    dff = filter_data(wilayah_terpilih, tahun_terpilih)
    agg_wil = dff.groupby(["shapeID", "shapeName"], as_index=False).agg(
        rerata_pm25=("pm25", "mean"),
        rerata_pm10=("pm10", "mean"),
        rerata_co=("co", "mean"),
        jumlah_observasi=("pm25", "count"),
    )
    gdf_export = peta_wilayah[["shapeID", "shapeName", "geometry"]].merge(
        agg_wil, on=["shapeID", "shapeName"], how="inner"
    )
    return dict(content=gdf_export.to_json(), filename="hasil_analisis_spasial_dki.geojson")

# 6. CALLBACK UNDUH RINGKASAN ANALISIS (TXT)
@app.callback(
    Output("download-ringkasan", "data"),
    Input("btn-ringkasan", "n_clicks"),
    [State("filter-wilayah", "value"), State("filter-tahun", "value")],
    prevent_initial_call=True,
)
def export_ringkasan(n_clicks, wilayah_terpilih, tahun_terpilih):
    dff = filter_data(wilayah_terpilih, tahun_terpilih)
    wil_str = ", ".join(wilayah_terpilih) if wilayah_terpilih else "Tidak ada"
    thn_str = ", ".join(str(t) for t in sorted(tahun_terpilih)) if tahun_terpilih else "Tidak ada"

    ringkas_wil = (
        dff.groupby("shapeName", as_index=False)
        .agg(
            rerata_pm25=("pm25", "mean"),
            maks_pm25=("pm25", "max"),
            rerata_pm10=("pm10", "mean"),
            observasi=("pm25", "count"),
        )
        .sort_values("rerata_pm25", ascending=False)
    )

    lines = [
        "=====================================================================",
        "RINGKASAN ANALISIS SPASIAL KUALITAS UDARA DKI JAKARTA (ISPU)",
        "=====================================================================",
        f"Wilayah Terpilih : {wil_str}",
        f"Tahun Observasi  : {thn_str}",
        f"Total Observasi  : {len(dff):,} baris data",
        f"Sensor Aktif     : {dff['kode_stasiun'].nunique()} Stasiun SPKU",
        f"Rerata PM2.5     : {dff['pm25'].mean():.2f} (ISPU)",
        f"Rerata PM10      : {dff['pm10'].mean():.2f} (ISPU)",
        "",
        "---------------------------------------------------------------------",
        "RINCIAN PER WILAYAH ADMINISTRASI (DIURUTKAN DARI PM2.5 TERTINGGI)",
        "---------------------------------------------------------------------",
    ]
    for _, r in ringkas_wil.iterrows():
        lines.append(
            f"- {r['shapeName']:<22} | PM2.5: {r['rerata_pm25']:6.2f} (Maks: {r['maks_pm25']:5.1f}) "
            f"| PM10: {r['rerata_pm10']:6.2f} | N: {int(r['observasi']):,}"
        )

    lines.extend([
        "",
        "---------------------------------------------------------------------",
        "CATATAN METODOLOGIS & BIAS DATA",
        "---------------------------------------------------------------------",
        "1. CRS Spasial: WGS 84 (EPSG:4326).",
        "2. Setiap kota administrasi diwakili 1 titik sensor SPKU; Kepulauan Seribu tidak memiliki sensor.",
        "3. Variabel suhu dan kelembapan merupakan data sintetis berlabel untuk analisis multivariat.",
    ])

    return dict(content="\n".join(lines), filename="ringkasan_kualitas_udara_dki.txt")

if __name__ == "__main__":
    app.run(debug=False, port=8051)