import streamlit as st
import asyncio
from cliente_mcp import consultar_mcp
from ia_mcp import preguntar_ia

st.set_page_config(
    page_title="PerúData IA",
    page_icon="🇵🇪",
    layout="wide"
)

st.title("🇵🇪 PerúData IA")
st.subheader("Asistente inteligente de datos públicos peruanos")

st.write(
    "Consulta información oficial del Ministerio de Educación "
    "del Perú mediante nuestro servidor MCP."
)

st.divider()

st.header("Consulta de datos educativos")

departamento = st.selectbox(
    "Selecciona un departamento:",
    ["PIURA", "LIMA", "AREQUIPA", "AMAZONAS",
     "CAJAMARCA", "LA LIBERTAD", "ANCASH",
     "ICA", "AYACUCHO", "HUANCAVELICA"]
)

tipo_consulta = st.radio(
    "¿Qué información deseas consultar?",
    ["Total de alumnos", "Alumnos extranjeros"]
)

if st.button("Consultar datos"):
    with st.spinner("Consultando datos del MINEDU..."):
        try:
            respuesta = asyncio.run(consultar_mcp(departamento))

            if respuesta.is_error:
                st.error("El servidor MCP devolvió un error.")

            else:
                datos = respuesta.structured_content

                if not datos:
                    import json
                    datos = json.loads(respuesta.content[0].text)

                if "mensaje" in datos:
                    st.warning(datos["mensaje"])

                else:
                    st.subheader("Resultados de " + departamento)

                    if tipo_consulta == "Total de alumnos":
                        st.metric(
                            "Total de alumnos",
                            f"{datos['total_alumnos']:,}"
                        )

                    else:
                        st.metric(
                            "Alumnos extranjeros",
                            f"{datos['alumnos_extranjeros']:,}"
                        )

                    st.caption(
                        "Fuente: MINEDU - Datos Abiertos Perú, 2024"
                    )

        except Exception as error:
            st.error("No se pudo realizar la consulta MCP.")
            st.write(str(error))

st.divider()

st.header("Asistente virtual de PerúData IA")

st.write(
    "Escribe una pregunta sobre los datos educativos "
    "del Ministerio de Educación del Perú."
)

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

for mensaje in st.session_state.mensajes:
    with st.chat_message(mensaje["rol"]):
        st.write(mensaje["contenido"])

pregunta = st.chat_input("Ejemplo: ¿Cuántos alumnos extranjeros hay en Piura?")

if pregunta:
    st.session_state.mensajes.append({
        "rol": "user",
        "contenido": pregunta
    })

    with st.chat_message("user"):
        st.write(pregunta)

    with st.chat_message("assistant"):
     with st.spinner("La IA está consultando los datos del MINEDU..."):
        try:
            respuesta = asyncio.run(preguntar_ia(pregunta))
            st.write(respuesta)

        except Exception as error:
            respuesta = "No se pudo procesar la consulta."
            st.error(respuesta)
            st.write(str(error))

    st.session_state.mensajes.append({
        "rol": "assistant",
        "contenido": respuesta
    })