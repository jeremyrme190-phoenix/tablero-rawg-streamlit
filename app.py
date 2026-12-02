"""
Tablero publicado con tu propia API — Herramientas de Visualización, Unidad III
API: RAWG Video Games Database — https://api.rawg.io/api
Endpoint: /games (los juegos más guardados por los usuarios)
Token: API Key de RAWG, en st.secrets["mi_token"].
        NUNCA va en el código ni en el repositorio.
"""
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

# Paleta del curso
GRIS = "#B9C3D1"
AZUL = "#1C4C9A"
PALETA = ["#1C4C9A", "#E69F00", "#56B4E9", "#009E73", "#0072B2"]

st.set_page_config(
    page_title="¿Qué hace grande a un videojuego? | RAWG",
    page_icon="🎮",
    layout="wide",
)

st.title("🎮 ¿Qué hace grande a un videojuego?")
st.markdown(
    "Tablero con los videojuegos más guardados de **RAWG Video Games Database**. "
    "Cada juego trae calificación de la comunidad, puntaje de Metacritic, "
    "número de calificaciones, tiempo de juego y fecha de lanzamiento. "
    "Usa los filtros de la izquierda: todo lo que ves cambia con ellos."
)

# ---------- Token: del Secrets, nunca del código ----------
try:
    TOKEN = st.secrets["mi_token"]
except Exception:
    st.error("Falta el token de RAWG.")
    st.info(
        "En tu equipo crea `.streamlit/secrets.toml` con:\n\n"
        '`mi_token = "tu-api-key-de-rawg"`\n\n'
        "Y en Streamlit Cloud pega esa misma línea en Settings → Secrets. "
        "Ese archivo nunca se sube al repositorio."
    )
    st.stop()

if not TOKEN or TOKEN.strip() in ("", "AQUI_VA_TU_TOKEN"):
    st.error("El token está vacío o sigue siendo el de ejemplo.")
    st.info("Pega tu API Key de RAWG en los Secrets, no el texto de ejemplo.")
    st.stop()

BASE = "https://api.rawg.io/api"


@st.cache_data(ttl=3600, show_spinner=False)
def cargar_juegos(token):
    """Consulta la API de RAWG. Va con caché: sin esto cada movimiento
    de un control dispararía una petición nueva y se agotaría el límite
    (el plan gratis es de 20,000 peticiones al mes)."""
    filas = []
    # 6 páginas x 40 = 240 juegos, ordenados por los más guardados (-added).
    # Así hay clásicos y estrenos, y después de limpiar quedan más de 200.
    for pagina in range(1, 7):
        r = requests.get(
            f"{BASE}/games",
            params={
                "key": token,
                "ordering": "-added",
                "page": pagina,
                "page_size": 40,
            },
            timeout=15,
        )
        if r.status_code == 401:
            raise ValueError("Token inválido (401). Revisa que sea tu API Key de RAWG.")
        if r.status_code == 403:
            raise ValueError("RAWG rechazó la llave (403). Revisa que esté activa.")
        if r.status_code != 200:
            raise ValueError(f"RAWG respondió con error {r.status_code} en la página {pagina}.")
        for j in r.json().get("results", []):
            generos = [g["name"] for g in (j.get("genres") or [])] or ["Sin género"]
            filas.append(
                {
                    "nombre": j.get("name", "Sin nombre"),
                    "fecha_lanzamiento": j.get("released"),
                    "rating": j.get("rating"),
                    "num_calificaciones": j.get("ratings_count"),
                    "metacritic": j.get("metacritic"),
                    "tiempo_juego_h": j.get("playtime"),
                    # Un juego tiene varios géneros: se guarda la lista completa.
                    # Usar solo el primer género sesgaba todo a "Action" (195 de 240).
                    "generos": generos,
                    "genero": ", ".join(generos),
                }
            )

    df = pd.DataFrame(filas)
    # Limpieza
    df["fecha_lanzamiento"] = pd.to_datetime(df["fecha_lanzamiento"], errors="coerce")
    df = df.dropna(subset=["fecha_lanzamiento", "rating", "num_calificaciones"])
    df["anio"] = df["fecha_lanzamiento"].dt.year.astype(int)
    df["tiempo_juego_h"] = pd.to_numeric(df["tiempo_juego_h"], errors="coerce").fillna(0)
    df = df.drop_duplicates(subset=["nombre", "anio"]).reset_index(drop=True)
    return df


# ---------- Carga con manejo de errores (nunca pantalla roja) ----------
try:
    with st.spinner("Consultando RAWG…"):
        df = cargar_juegos(TOKEN)
except ValueError as e:
    st.error(f"No se pudo cargar la API: {e}")
    st.stop()
except Exception:
    st.error("No se pudo conectar con RAWG. Revisa tu conexión e inténtalo de nuevo.")
    st.stop()

if df.empty or len(df) < 200:
    st.error(f"RAWG devolvió solo {len(df)} juegos limpios. Se necesitan al menos 200.")
    st.stop()

# ---------- Controles en la barra lateral (todos cambian lo que se muestra) ----------
st.sidebar.header("Filtros")
anio_min, anio_max = int(df["anio"].min()), int(df["anio"].max())
rango_anios = st.sidebar.slider(
    "Año de lanzamiento", anio_min, anio_max, (anio_min, anio_max)
)
generos_disponibles = sorted(df["generos"].explode().unique().tolist())
generos_elegidos = st.sidebar.multiselect(
    "Género", generos_disponibles, default=generos_disponibles
)
rating_min = st.sidebar.slider("Rating mínimo de la comunidad (0–5)", 0.0, 5.0, 0.0, 0.5)

df_f = df[
    (df["anio"] >= rango_anios[0])
    & (df["anio"] <= rango_anios[1])
    & (df["rating"] >= rating_min)
    & (df["generos"].apply(lambda gs: any(g in generos_elegidos for g in gs)))
].copy()

if df_f.empty:
    st.warning(
        "No hay juegos en ese rango. Baja el rating mínimo, "
        "amplía los años o elige más géneros."
    )
    st.stop()

st.caption(
    f"Mostrando **{len(df_f)} de {len(df)}** juegos limpios de RAWG · "
    f"años {rango_anios[0]}–{rango_anios[1]}"
)

# ---------- Indicadores ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Juegos en el filtro", f"{len(df_f)}")
c2.metric("Rating promedio", f"{df_f['rating'].mean():.2f} / 5")
meta = df_f["metacritic"].dropna()
c3.metric("Metacritic promedio", f"{meta.mean():.0f} / 100" if len(meta) else "Sin dato")
c4.metric(
    "Con rating ≥ 4",
    f"{(df_f['rating'] >= 4).mean() * 100:.0f} %",
)

# ---------- Gráfica 1 · Distribución ----------
st.subheader("Distribución: ¿cómo se reparten los ratings?")
fig1 = px.histogram(
    df_f, x="rating", nbins=20, color_discrete_sequence=[AZUL],
)
fig1.update_layout(
    xaxis_title="Rating de la comunidad (0–5)",
    yaxis_title="Número de juegos",
    bargap=0.05,
)
mediana = df_f["rating"].median()
st.plotly_chart(fig1, use_container_width=True)
st.markdown(
    f"**Lectura:** el rating mediano es **{mediana:.2f} / 5**. "
    "La mayoría se acumula entre 3.5 y 4.5: entre los más guardados casi no hay "
    "juegos muy mal calificados, y los de 4.8 o más son casos extremos, pocos."
)

# ---------- Gráfica 2 · Comparación ----------
st.subheader("Comparación: ¿qué género tiene mejor rating promedio?")
# Un juego cuenta en cada uno de sus géneros (explode), si no todo sería Action.
por_genero = (
    df_f.explode("generos")
    .groupby("generos")
    .agg(rating_promedio=("rating", "mean"), n=("nombre", "count"))
    .reset_index()
    .rename(columns={"generos": "genero"})
    .query("n >= 5")
    .sort_values("rating_promedio", ascending=True)
)
mejor_genero = por_genero.iloc[-1]["genero"]
mejor_valor = por_genero.iloc[-1]["rating_promedio"]
fig2 = px.bar(
    por_genero, x="rating_promedio", y="genero", orientation="h",
    color="genero", color_discrete_sequence=PALETA,
)
fig2.update_layout(
    xaxis_title="Rating promedio (0–5)",
    yaxis_title="Género",
    showlegend=False,
)
st.plotly_chart(fig2, use_container_width=True)
st.markdown(
    f"**Lectura:** **{mejor_genero}** lidera con **{mejor_valor:.2f} / 5** en promedio. "
    "La diferencia entre géneros es de menos de un punto: el género pesa, "
    "pero no decide solo si un juego gusta o no."
)

# ---------- Gráfica 3 · Relación ----------
st.subheader("Relación: ¿la crítica y la comunidad coinciden?")
df_rel = df_f.dropna(subset=["metacritic"]).copy()
corr = df_rel["metacritic"].corr(df_rel["rating"]) if len(df_rel) > 2 else 0
fig3 = px.scatter(
    df_rel, x="metacritic", y="rating",
    hover_name="nombre", hover_data=["anio", "num_calificaciones"],
    color_discrete_sequence=[AZUL], opacity=0.7,
)
fig3.update_layout(
    xaxis_title="Metacritic (0–100)",
    yaxis_title="Rating de la comunidad (0–5)",
)
st.plotly_chart(fig3, use_container_width=True)
st.markdown(
    f"**Lectura:** la correlación es **r = {corr:.2f}**. "
    "En general suben juntas: lo que la crítica puntúa alto, la comunidad "
    "también lo valora alto, aunque hay juegos con Metacritic medio y rating "
    "alto, queridos por los jugadores más que por la prensa."
)

# ---------- Gráfica 4 · Evolución ----------
st.subheader("Evolución: ¿cómo cambió la presencia de juegos muy guardados con el tiempo?")
por_anio = df_f.groupby("anio").size().reset_index(name="juegos")
anio_pico = por_anio.loc[por_anio["juegos"].idxmax(), "anio"]
fig4 = px.line(
    por_anio, x="anio", y="juegos", markers=True,
    color_discrete_sequence=[AZUL],
)
fig4.update_layout(
    xaxis_title="Año de lanzamiento",
    yaxis_title="Número de juegos",
)
st.plotly_chart(fig4, use_container_width=True)
st.markdown(
    f"**Lectura:** el año con más juegos en este grupo es **{int(anio_pico)}**. "
    "La curva sube en las últimas décadas: no es que antes no hubiera grandes "
    "juegos, es que los usuarios de RAWG guardan sobre todo juegos recientes."
)

# ---------- Tabla ----------
st.subheader("Los 10 mejor calificados en tu filtro")
top10 = df_f.sort_values("rating", ascending=False).head(10)[
    ["nombre", "anio", "genero", "rating", "metacritic", "num_calificaciones", "tiempo_juego_h"]
]
top10.columns = [
    "Juego", "Año", "Género", "Rating (0–5)",
    "Metacritic (0–100)", "Núm. de calificaciones", "Tiempo de juego (h)",
]
st.dataframe(top10, use_container_width=True, hide_index=True)

st.divider()
st.caption(
    "Fuente: RAWG Video Games Database — https://rawg.io — API /games. "
    "Datos en caché por 1 hora con @st.cache_data."
)
