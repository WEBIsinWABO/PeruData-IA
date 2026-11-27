
import streamlit as st
import asyncio
import json
import pandas as pd

from cliente_mcp import consultar_mcp
from ia_mcp import preguntar_ia


# CONFIGURACIÓN DE LA PÁGINA

st.set_page_config(
    page_title="PerúData IA | Asistente educativo",
    page_icon="🇵🇪",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ESTILOS

st.markdown("""
<style>

/* Espaciado de la página */

.block-container {
    max-width: 1250px;
    padding-top: 1.8rem;
    padding-bottom: 3rem;
}

/* Títulos */

h1, h2, h3 {
    letter-spacing: -0.5px;
}

h1 {
    font-weight: 800;
}

/* Presentación principal */

.hero {
    background: linear-gradient(
        115deg,
        #14243f 0%,
        #20395c 65%,
        #304e70 100%
    );
    border: 1px solid #354b69;
    border-radius: 20px;
    padding: 30px 35px;
    margin-bottom: 22px;
    color: white;
}

.hero-etiqueta {
    color: #ffb46b;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin-bottom: 12px;
}

.hero-titulo {
    font-size: 2.7rem;
    font-weight: 800;
    line-height: 1.15;
    color: white;
    margin-bottom: 12px;
}

.hero-descripcion {
    font-size: 1.05rem;
    color: #d6e1ef;
    line-height: 1.7;
    max-width: 800px;
}

.hero-etiquetas {
    margin-top: 20px;
}

.hero-etiquetas span {
    display: inline-block;
    background: rgba(255,255,255,0.10);
    padding: 7px 12px;
    margin-right: 7px;
    margin-bottom: 6px;
    border-radius: 20px;
    font-size: 0.80rem;
    color: #f0f4fa;
}

/* Pestañas más visibles */

.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
    padding-bottom: 8px;
}

.stTabs [data-baseweb="tab"] {
    min-height: 55px;
    padding: 12px 20px;
    font-size: 16px;
    font-weight: 650;
    border-radius: 10px 10px 0 0;
}

.stTabs [data-baseweb="tab"] p {
    font-size: 16px;
    font-weight: 650;
}

.stTabs [aria-selected="true"] {
    color: #f08a3c;
}

/* Indicadores */

div[data-testid="stMetric"] {
    border: 1px solid rgba(150, 150, 150, 0.25);
    border-radius: 14px;
    padding: 20px;
}

div[data-testid="stMetricValue"] {
    font-size: 2rem;
    font-weight: 750;
}

/* Botones */

div.stButton > button[kind="primary"] {
    background: #e97824;
    border-color: #e97824;
    color: white;
    font-weight: 700;
    border-radius: 10px;
}

div.stButton > button[kind="primary"]:hover {
    background: #f18b40;
    border-color: #f18b40;
    color: white;
}

/* Chat */

div[data-testid="stChatMessage"] {
    border-radius: 13px;
}

/* Separadores */

hr {
    margin-top: 1.5rem;
    margin-bottom: 1.5rem;
}

</style>
""", unsafe_allow_html=True)


# CONSTANTES

DEPARTAMENTOS = [
    "PIURA",
    "LIMA",
    "AREQUIPA",
    "AMAZONAS",
    "CAJAMARCA",
    "LA LIBERTAD",
    "ANCASH",
    "ICA",
    "AYACUCHO",
    "HUANCAVELICA"
]

URL_FUENTE = (
    "https://www.datosabiertos.gob.pe/sites/default/files/"
    "IIEE%20de%20Gesti%C3%B3n%20P%C3%BAblica%20"
    "%E2%80%93%20Informaci%C3%B3n%20de%20Alumnos%20"
    "Extranjeros%20y%20Docentes%202024.csv"
)


# FUNCIONES

def mostrar_numero(numero):
    return f"{int(numero):,}".replace(",", " ")


@st.cache_data(ttl=3600, show_spinner=False)
def obtener_datos(departamento):
    respuesta = asyncio.run(consultar_mcp(departamento))

    if respuesta.is_error:
        raise ValueError(
            "El servidor MCP devolvió un error."
        )

    datos = respuesta.structured_content

    if not datos:
        datos = json.loads(respuesta.content[0].text)

    if "mensaje" in datos:
        raise ValueError(datos["mensaje"])

    return datos


def mensaje_error_ia(error):
    descripcion = str(error).lower()

    if (
        "429" in descripcion
        or "rate_limit" in descripcion
        or "quota" in descripcion
    ):
        return (
            "El servicio de inteligencia artificial "
            "ha alcanzado temporalmente su límite "
            "gratuito de consultas. "
            "Puedes seguir utilizando las estadísticas "
            "y las comparaciones de PerúData IA."
        )

    return (
        "El asistente no está disponible en este momento. "
        "Por favor, intenta nuevamente más tarde."
    )


# ENCABEZADO PRINCIPAL
st.markdown("""
<div class="hero">
<div class="hero-etiqueta">
INTELIGENCIA ARTIFICIAL Y DATOS PÚBLICOS
</div>

<div class="hero-titulo">
🇵🇪 PerúData IA
</div>

<div class="hero-descripcion">
Tu asistente inteligente para explorar la educación peruana.
Consulta estadísticas oficiales, compara departamentos
y realiza preguntas en lenguaje natural mediante
nuestro servidor MCP.
</div>

<div class="hero-etiquetas">
<span>🤖 Asistente con IA</span>
<span>🔗 Protocolo MCP</span>
<span>📊 Datos MINEDU 2024</span>
</div>
</div>
""", unsafe_allow_html=True)



# NAVEGACIÓN

# NAVEGACIÓN

inicio, asistente, consultas, comparacion, fuente = st.tabs([
    "🏠 Inicio",
    "🤖 Asistente IA",
    "📊 Consultas",
    "📈 Comparación",
    "📚 Fuente de datos"
])


# PESTAÑA 1: ASISTENTE IA

with asistente:

    st.header("🤖 Asistente inteligente")

    st.write(
        "Realiza preguntas sobre la matrícula escolar y "
        "los alumnos extranjeros de los departamentos "
        "incluidos en nuestro conjunto de datos."
    )

    with st.container(border=True):
        st.markdown("#### ¿Cómo funciona?")

        st.write(
            "Tu pregunta es interpretada por un modelo de "
            "inteligencia artificial. Cuando necesita información, "
            "utiliza las herramientas de nuestro servidor MCP "
            "para consultar el dataset educativo."
        )

        st.caption(
            "Fuente: Ministerio de Educación del Perú | "
            "Datos correspondientes a 2024"
        )

    st.markdown("#### Prueba con estas preguntas")

    col1, col2 = st.columns(2)

    pregunta_ejemplo = None

    with col1:
        if st.button(
            "¿Cuántos alumnos hay en Piura?",
            use_container_width=True,
            key="pregunta_piura"
        ):
            pregunta_ejemplo = (
                "¿Cuántos alumnos hay en Piura?"
            )

        if st.button(
            "¿Cuántos alumnos extranjeros hay en Arequipa?",
            use_container_width=True,
            key="pregunta_arequipa"
        ):
            pregunta_ejemplo = (
                "¿Cuántos alumnos extranjeros hay en Arequipa?"
            )

    with col2:
        if st.button(
            "¿Cuántos alumnos extranjeros hay en Lima?",
            use_container_width=True,
            key="pregunta_lima"
        ):
            pregunta_ejemplo = (
                "¿Cuántos alumnos extranjeros hay en Lima?"
            )

        if st.button(
            "¿Cuántos registros tiene Piura?",
            use_container_width=True,
            key="pregunta_registros"
        ):
            pregunta_ejemplo = (
                "¿Cuántos registros tiene Piura?"
            )

    st.divider()

    st.subheader("Conversa con PerúData IA")

    if "mensajes" not in st.session_state:
        st.session_state.mensajes = []

    if not st.session_state.mensajes:
        st.info(
            "👋 ¡Bienvenido! Soy PerúData IA. "
            "Escribe una pregunta o selecciona "
            "alguno de los ejemplos anteriores."
        )

    for mensaje in st.session_state.mensajes:
        with st.chat_message(mensaje["rol"]):
            st.write(mensaje["contenido"])

    pregunta_escrita = st.chat_input(
        "Pregúntame sobre los datos educativos del Perú..."
    )

    pregunta = pregunta_ejemplo or pregunta_escrita

    if pregunta:

        st.session_state.mensajes.append({
            "rol": "user",
            "contenido": pregunta
        })

        with st.chat_message("user"):
            st.write(pregunta)

        with st.chat_message("assistant"):
            with st.spinner(
                "Analizando la pregunta y consultando MCP..."
            ):

                try:
                    respuesta = asyncio.run(
                        preguntar_ia(pregunta)
                    )

                    if not respuesta:
                        raise ValueError(
                            "La IA no devolvió contenido."
                        )

                    st.write(respuesta)

                except Exception as error:
                    respuesta = mensaje_error_ia(error)
                    st.warning(respuesta)

        st.session_state.mensajes.append({
            "rol": "assistant",
            "contenido": respuesta
        })

    col_limpiar, col_info = st.columns([1, 3])

    with col_limpiar:
        if st.button(
            "🗑️ Limpiar chat",
            use_container_width=True
        ):
            st.session_state.mensajes = []
            st.rerun()

    with col_info:
        st.caption(
            "El asistente utiliza GroqCloud. "
            "La disponibilidad depende de los "
            "límites gratuitos del servicio."
        )


# PESTAÑA 2: CONSULTAS

with consultas:

    st.header("📊 Consultas educativas")

    st.write(
        "Consulta los principales indicadores "
        "de matrícula escolar de un departamento."
    )

    with st.container(border=True):

        departamento = st.selectbox(
            "Selecciona un departamento:",
            DEPARTAMENTOS
        )

        consultar = st.button(
            "Consultar datos",
            type="primary",
            use_container_width=True
        )

    if consultar:

        with st.spinner(
            "Obteniendo información del servidor MCP..."
        ):

            try:
                datos = obtener_datos(departamento)

                st.session_state.resultado_consulta = {
                    "departamento": departamento,
                    "datos": datos
                }

            except Exception:
                st.session_state.resultado_consulta = None
                st.error(
                    "No se pudo consultar el departamento. "
                    "Intenta nuevamente."
                )

    if st.session_state.get("resultado_consulta"):

        resultado = st.session_state.resultado_consulta

        nombre = resultado["departamento"]
        datos = resultado["datos"]

        total = int(datos["total_alumnos"])
        extranjeros = int(datos["alumnos_extranjeros"])

        nacionales_y_otros = max(
            total - extranjeros, 0
        )

        porcentaje = (
            extranjeros / total * 100
            if total > 0 else 0
        )

        st.subheader("Resultados de " + nombre)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "👥 Total de alumnos",
                mostrar_numero(total)
            )

        with col2:
            st.metric(
                "🌎 Alumnos extranjeros",
                mostrar_numero(extranjeros)
            )

        with col3:
            st.metric(
                "📌 Porcentaje extranjero",
                f"{porcentaje:.2f}%"
            )

        st.write("")

        st.subheader("Distribución de estudiantes")

        with st.container(border=True):

            st.write(
                "Proporción de alumnos extranjeros "
                "respecto del total de estudiantes registrados."
            )

            st.markdown(
                "**Alumnos extranjeros: "
                + f"{porcentaje:.2f}%**"
            )

            st.progress(
                min(max(porcentaje / 100, 0), 1)
            )

            izquierda, derecha = st.columns(2)

            with izquierda:
                st.metric(
                    "Alumnos extranjeros",
                    mostrar_numero(extranjeros)
                )

            with derecha:
                st.metric(
                    "Demás alumnos registrados",
                    mostrar_numero(nacionales_y_otros)
                )

            st.caption(
                "La barra representa la proporción "
                "de alumnos extranjeros sobre la matrícula total. "
                "El resto corresponde a los demás alumnos registrados."
            )

        st.info(
            "Los resultados corresponden al dataset "
            "publicado por el MINEDU para el año 2024."
        )


# PESTAÑA 3: COMPARACIÓN

with comparacion:

    st.header("📈 Comparación de departamentos")

    st.write(
        "Analiza las diferencias entre los diez "
        "departamentos incluidos en el dataset."
    )

    indicador = st.selectbox(
        "Selecciona el indicador:",
        [
            "Total de alumnos",
            "Alumnos extranjeros",
            "Porcentaje de alumnos extranjeros"
        ]
    )

    if st.button(
        "Generar comparación",
        type="primary",
        use_container_width=True
    ):

        registros = []
        errores = []

        barra = st.progress(0)

        with st.spinner(
            "Consultando los departamentos mediante MCP..."
        ):

            for indice, nombre in enumerate(DEPARTAMENTOS):

                try:
                    datos = obtener_datos(nombre)

                    total = int(datos["total_alumnos"])

                    extranjeros = int(
                        datos["alumnos_extranjeros"]
                    )

                    porcentaje = (
                        extranjeros / total * 100
                        if total > 0 else 0
                    )

                    registros.append({
                        "Departamento": nombre,
                        "Total de alumnos": total,
                        "Alumnos extranjeros": extranjeros,
                        "Porcentaje de alumnos extranjeros":
                            round(porcentaje, 2)
                    })

                except Exception:
                    errores.append(nombre)

                barra.progress(
                    (indice + 1) / len(DEPARTAMENTOS)
                )

        st.session_state.comparacion_datos = registros
        st.session_state.comparacion_errores = errores

    if st.session_state.get("comparacion_datos"):

        tabla = pd.DataFrame(
            st.session_state.comparacion_datos
        )

        if not tabla.empty:

            tabla_ordenada = tabla.sort_values(
                by=indicador,
                ascending=False
            )

            st.subheader("Resultados comparativos")

            st.bar_chart(
                tabla_ordenada,
                x="Departamento",
                y=indicador,
                horizontal=True,
                color="#e97824",
                height=430
            )

            st.subheader("Tabla de datos")

            st.dataframe(
                tabla_ordenada,
                hide_index=True,
                use_container_width=True
            )

            st.caption(
                "Los resultados se limitan a los "
                "departamentos disponibles en el CSV de 2024."
            )

    if st.session_state.get("comparacion_errores"):
        st.warning(
            "No se pudieron consultar algunos departamentos: "
            + ", ".join(
                st.session_state.comparacion_errores
            )
        )


# PESTAÑA 4: INICIO

with inicio:

    st.header("🏠 Conoce PerúData IA")

    st.write(
        "PerúData IA es un proyecto académico que integra "
        "datos públicos del Estado peruano con herramientas "
        "de inteligencia artificial mediante el protocolo "
        "Model Context Protocol (MCP)."
    )

    st.subheader("¿Qué puedes hacer?")

    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown("### 🤖 Consultar con IA")
            st.write(
                "Realiza preguntas en lenguaje natural "
                "sobre los datos educativos."
            )

    with col2:
        with st.container(border=True):
            st.markdown("### 📊 Analizar estadísticas")
            st.write(
                "Consulta matrículas, alumnos extranjeros "
                "y sus porcentajes."
            )

    with col3:
        with st.container(border=True):
            st.markdown("### 📈 Comparar regiones")
            st.write(
                "Compara los departamentos mediante "
                "gráficos y tablas."
            )

    st.subheader("Tecnologías del proyecto")

    st.markdown(
        "**Python · MCP · Streamlit · GroqCloud · "
        "Pandas · GitHub**"
    )

    st.subheader("Objetivo del proyecto")

    st.write(
        "Demostrar que un modelo de inteligencia artificial "
        "puede acceder a información estructurada del Estado "
        "mediante herramientas expuestas por un servidor MCP."
    )

    st.caption(
        "Actualmente trabajamos con una copia local "
        "del conjunto de datos oficial del MINEDU, 2024."
    )


# PESTAÑA 5: FUENTE DE DATOS

with fuente:

    st.header("📚 Fuente oficial de datos")

    st.write(
        "La información utilizada en PerúData IA "
        "proviene de la Plataforma Nacional de "
        "Datos Abiertos del Perú."
    )

    with st.container(border=True):

        st.markdown("### Información del dataset")

        st.write(
            "**Entidad responsable:** "
            "Ministerio de Educación del Perú"
        )

        st.write("**Año de referencia:** 2024")

        st.write("**Formato del archivo:** CSV")

        st.write(
            "**Cobertura de la aplicación:** "
            "10 departamentos"
        )

        st.write(
            "**Variables consultadas:** "
            "matrícula total y alumnos extranjeros"
        )

        st.link_button(
            "🔗 Ver archivo oficial del MINEDU",
            URL_FUENTE
        )

    st.subheader("Arquitectura del sistema")

    st.code(
        "Portal de Datos Abiertos del Perú\n"
        "                ↓\n"
        "        CSV descargado\n"
        "                ↓\n"
        "      Servidor MCP Python\n"
        "                ↓\n"
        "     Herramientas de consulta\n"
        "                ↓\n"
        "  Streamlit + Asistente con IA",
        language="text"
    )

    st.subheader("Actualización de la información")

    st.info(
        "Actualmente, la aplicación consulta una "
        "copia local del dataset oficial de 2024. "
        "No existe una conexión en tiempo real "
        "con el portal del Estado."
    )

    st.write(
        "Como mejora futura, se propone implementar "
        "un mecanismo de actualización automática "
        "que permita obtener nuevas versiones "
        "del archivo desde una fuente oficial "
        "compatible con accesos automatizados."
    )

    st.write(
        "El proceso incluiría la descarga, "
        "validación de datos, actualización del "
        "archivo local y conservación de una "
        "copia de respaldo."
    )


# PIE DE PÁGINA

st.divider()

st.caption(
    "🇵🇪 PerúData IA | Proyecto académico | "
    "Datos oficiales MINEDU 2024 | "
    "Python + MCP + Inteligencia Artificial"
)
