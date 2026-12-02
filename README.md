# Tablero publicado con tu propia API — RAWG (videojuegos)

Tablero en Streamlit con la API de **RAWG Video Games Database**.
Pregunta: ¿qué hace grande a un videojuego?

## API usada
- **RAWG**, gratis y al momento. Devuelve JSON. Plan gratis: 20,000 peticiones al mes,
  solo para proyectos no comerciales, y pide dar crédito a RAWG con enlace.
- Endpoint: `/games` (ordenado por los más guardados, `-added`, 6 páginas × 40 = 240 juegos).
- Después de limpiar quedan más de 200 registros, con 3 columnas numéricas
  (rating 0–5, número de calificaciones, Metacritic 0–100 y tiempo de juego en horas)
  y fecha de lanzamiento + género (categórica).
- No es Banxico ni Open-Meteo, que son las prohibidas en la actividad.

## 1. Conseguir el token (1 minuto, gratis)
1. Crea cuenta en https://rawg.io/signup
2. Ve a https://rawg.io/apidocs y pulsa **Get API Key**.
3. Copia tu **API Key** (una cadena de letras y números).
4. **Nunca pegues el token en el chat, en el código ni en una captura.**

## 2. Probar en tu equipo
```bash
# En la carpeta del proyecto:
# 1) crea .streamlit/secrets.toml con:
#    mi_token = "tu-api-key-de-rawg"
#    (ese archivo NO se sube, está en .gitignore)
python -m venv venv
venv\Scripts\activate        # en Windows
# source venv/bin/activate   # en Mac/Linux
pip install -r requirements.txt
streamlit run app.py
```

## 3. Publicar
1. Crea un repositorio **público** en GitHub (tu cuenta jeremyrme190-phoenix),
   por ejemplo `tablero-rawg-streamlit`, y sube solo:
   `app.py`, `requirements.txt`, `.gitignore`, `.streamlit/secrets.toml.ejemplo`, `README.md`.
   Verifica en la web de GitHub que NO aparece `secrets.toml` ni el token.
2. En https://share.streamlit.io → **Create app** → elige repositorio, rama `main` y archivo `app.py`.
3. Antes de desplegar, en **Advanced settings → Secrets** pega la misma línea:
   `mi_token = "tu-api-key-de-rawg"`
4. Abre la liga `*.streamlit.app` **desde el celular con datos móviles, no con wifi**.
   Esa es la prueba de que está en internet.

## Qué cumple el tablero
- 4 gráficas, 4 tipos de pregunta: distribución (histograma del rating),
  comparación (rating promedio por género), relación (Metacritic vs. rating de la comunidad)
  y evolución (juegos por año).
- 3 controles que sí cambian lo que se muestra: año de lanzamiento, género y rating mínimo.
- 4 tarjetas `st.metric`: juegos en el filtro, rating promedio,
  Metacritic promedio y % con rating ≥ 4.
- `@st.cache_data` (1 hora) en la consulta a la API.
- Manejo de errores: si falta el token, si es inválido (401), si la API falla
  o si no hay datos en el filtro, avisa con mensaje claro y se detiene, sin pantalla roja.
- Paleta del curso: gris #B9C3D1, azul #1C4C9A, y #E69F00, #56B4E9, #009E73, #0072B2.
- Títulos con hallazgo, ejes con nombre y unidad.
- Crédito a RAWG con enlace en el pie del tablero, como pide su plan gratis.

## Entregables (Classroom)
- Liga de la app `.streamlit.app`
- Liga del repositorio público (sin token)
- `reporte.pdf` (máx. 3 páginas): qué API usaste y para qué sirve, captura del
  tablero completo, por cada gráfica la pregunta que responde y 2–3 renglones
  de lectura, y un párrafo final sobre qué fue lo más difícil.
