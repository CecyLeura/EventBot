"""EventBot - Salon Destellos | Aplicacion Streamlit."""

import tempfile
from pathlib import Path

import streamlit as st

from src.fabrica_agente import crear_agente

st.set_page_config(
    page_title="EventBot - Salon Destellos",
    page_icon="✨",
    layout="centered"
)

RUTA_PROYECTO = Path(__file__).resolve().parent

st.title("✨ EventBot - Salón Destellos")
st.caption("Asistente inteligente para eventos sociales")

# Inicializar el agente por sesion de Streamlit.
# No compartir historial entre diferentes usuarios.
if "agente" not in st.session_state:
    try:
        with st.spinner("Inicializando EventBot..."):
            st.session_state.agente = crear_agente(
                ruta_proyecto=str(RUTA_PROYECTO)
            )
            st.session_state.mensajes = []
    except Exception:
        st.error(
            "No fue posible inicializar los modelos de EventBot. "
            "Revisa la configuración del despliegue."
        )
        st.stop()

agente = st.session_state.agente

with st.sidebar:
    st.header("Salón Destellos")
    st.write(
        "Consulta nuestros paquetes, precios, "
        "promociones, disponibilidad y servicios."
    )
    st.info(
        "Proyecto académico. El salón y sus datos "
        "comerciales son simulados."
    )

    if st.button("Nueva conversación"):
        # Crear otro agente para reiniciar el contexto.
        del st.session_state.agente
        st.session_state.mensajes = []
        st.rerun()

tab_chat, tab_imagen = st.tabs([
    "💬 Chat",
    "🖼️ Clasificar fotografía"
])

with tab_chat:
    st.subheader("Habla con EventBot")

    for mensaje in st.session_state.mensajes:
        with st.chat_message(mensaje["rol"]):
            st.write(mensaje["texto"])

    pregunta = st.chat_input(
        "¿Qué te gustaría saber sobre Salón Destellos?"
    )

    if pregunta:
        st.session_state.mensajes.append({
            "rol": "user",
            "texto": pregunta
        })

        try:
            resultado = agente.procesar_texto(pregunta)
            respuesta = resultado["respuesta"]
        except Exception:
            respuesta = (
                "No pude procesar tu consulta. "
                "Inténtalo nuevamente."
            )

        st.session_state.mensajes.append({
            "rol": "assistant",
            "texto": respuesta
        })
        st.rerun()

with tab_imagen:
    st.subheader("Identifica el tipo de evento")
    st.write(
        "Carga una fotografía de boda, XV años "
        "o evento corporativo."
    )

    archivo = st.file_uploader(
        "Selecciona una fotografía",
        type=["jpg", "jpeg", "png"]
    )

    if archivo is not None:
        st.image(archivo, caption="Fotografía seleccionada")

        if st.button("Clasificar fotografía", type="primary"):
            ruta_temporal = None

            try:
                if archivo.size > 5 * 1024 * 1024:
                    st.error("El archivo supera los 5 MB.")
                else:
                    extension = Path(archivo.name).suffix.lower()

                    with tempfile.NamedTemporaryFile(
                        suffix=extension,
                        delete=False
                    ) as temporal:
                        temporal.write(archivo.getvalue())
                        ruta_temporal = Path(temporal.name)

                    with st.spinner("Analizando fotografía..."):
                        resultado = agente.procesar_imagen(
                            str(ruta_temporal)
                        )

                    st.success("Clasificación realizada")
                    st.write(resultado["respuesta"])

                    st.metric(
                        "Categoría identificada",
                        resultado["categoria"]
                    )
                    st.metric(
                        "Puntuación del modelo",
                        f"{float(resultado['confianza']):.1%}"
                    )
                    st.caption(
                        "Resultado orientativo. Esta puntuación "
                        "no garantiza que la clasificación sea correcta."
                    )

            except Exception:
                st.error(
                    "No se pudo procesar la fotografía. "
                    "Verifica que sea una imagen válida."
                )

            finally:
                if ruta_temporal is not None:
                    ruta_temporal.unlink(missing_ok=True)

st.divider()
st.caption(
    "EventBot - Proyecto Final de Inteligencia Artificial"
)
