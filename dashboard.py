import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import psycopg2
import time

# -----------------------------
# CONEXIÓN A LA BASE DE DATOS
# -----------------------------
CONN_PARAMS = {
    'host': 'localhost',
    'port': '5432',
    'dbname': 'BancoSolDB',
    'user': 'postgres',
    'password': '13443741'
}

def get_connection():
    return psycopg2.connect(**CONN_PARAMS)

# -----------------------------
# FUNCIÓN PARA MEDIR TIEMPOS
# -----------------------------
def time_query(query, params=None, repeats=3):
    times = []
    rows_count = 0
    conn = get_connection()
    cur = conn.cursor()
    for _ in range(repeats):
        start = time.time()
        cur.execute(query, params)
        rows = cur.fetchall()
        end = time.time()
        times.append(end - start)
        rows_count = len(rows)
    cur.close()
    conn.close()
    return times, rows_count

# -----------------------------
# CONSULTAS A MEDIR
# -----------------------------
queries = {
    "clientes_nombre": ("SELECT * FROM clientes WHERE nombre_completo ILIKE %s;", ('%Juan%',)),
    "cuentas_saldo": ("SELECT * FROM cuentas WHERE saldo > %s;", (1000,)),
    "prestamos_estado": ("SELECT * FROM prestamos WHERE estado = %s;", ('activo',))
}

REPEATS = 5

# -----------------------------
# EJECUCIÓN SIN ÍNDICES
# -----------------------------
results_sin = []
for name, (q, params) in queries.items():
    times, rows = time_query(q, params=params, repeats=REPEATS)
    avg = sum(times)/len(times)
    results_sin.append({
        'consulta': name,
        'promedio_s': avg,
        'filas': rows,
        'estado': 'Sin índice'
    })

# -----------------------------
# EJECUCIÓN CON ÍNDICES
# -----------------------------
results_con = []
for name, (q, params) in queries.items():
    times, rows = time_query(q, params=params, repeats=REPEATS)
    avg = sum(times)/len(times)
    results_con.append({
        'consulta': name,
        'promedio_s': avg,
        'filas': rows,
        'estado': 'Con índice'
    })

# -----------------------------
# COMBINAR RESULTADOS
# -----------------------------
df_sin = pd.DataFrame(results_sin)
df_con = pd.DataFrame(results_con)
df_comparacion = pd.concat([df_sin, df_con])

# -----------------------------
# DASHBOARD CON STREAMLIT
# -----------------------------
st.set_page_config(
    page_title="Dashboard BancoSolDB",
    page_icon="favicon.png",  
    layout="centered"
)

# Crear tres columnas: izquierda (logo INGSISTEMAS), centro (título), derecha (logo IIIS)
col1, col2, col3 = st.columns([1, 4, 1])  # Ajustá proporciones si querés más espacio para el título

# Logo de Ingeniería de Sistemas a la izquierda
with col1:
    st.image("INGSISTEMAS.png", width=100)

# Título centrado
with col2:
    st.markdown("<h2 style='text-align: center;'>📊 Dashboard de Rendimiento de Consultas - BancoSolDB</h2>", unsafe_allow_html=True)

# Logo de IIIS a la derecha
with col3:
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    st.image("IIIS.png", width=100)


st.subheader("📋 Datos comparativos")
st.dataframe(df_comparacion)

st.subheader("⏱️ Comparación de tiempos promedio")
fig, ax = plt.subplots()
df_comparacion.groupby(['consulta', 'estado'])['promedio_s'].mean().unstack().plot(kind='bar', ax=ax)
plt.ylabel("Segundos")
plt.title("Tiempos promedio por consulta")
st.pyplot(fig)