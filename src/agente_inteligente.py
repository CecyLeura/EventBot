from pathlib import Path
from src.eventbot import EventBot
from src.clasificador_intenciones import ClasificadorIntenciones

class AgenteInteligente:
    def __init__(self, ruta_proyecto=None,
                 ruta_modelo_nlp=None, ruta_modelo_cnn=None):
        self.nombre = "Agente EventBot"
        self.tipo = "Hibrido"
        self.historial_decisiones = []

        self.chatbot = EventBot(
            ruta_proyecto=ruta_proyecto,
            ruta_modelo_cnn=ruta_modelo_cnn
        )
        self.chatbot.iniciar_sesion()

        self.clasificador_nlp = None
        if ruta_modelo_nlp:
            self.clasificador_nlp = ClasificadorIntenciones()
            self.clasificador_nlp.cargar_modelo(str(ruta_modelo_nlp))

    def analizar_solicitud(self, tipo_entrada):
        componentes = {
            "texto": "NLP y chatbot",
            "imagen": "Clasificador CNN"
        }
        decision = {
            "tipo_entrada": tipo_entrada,
            "componente": componentes.get(tipo_entrada, "No identificado")
        }
        self.historial_decisiones.append(decision)
        return decision

    def determinar_estrategia(self, intencion_nlp, intencion_reglas):
        if intencion_nlp is None:
            return "solo_reglas"
        if intencion_nlp == intencion_reglas:
            return "coincidencia"
        return "discrepancia"

    def procesar_texto(self, mensaje):
        if not isinstance(mensaje, str):
            raise TypeError("El mensaje debe ser texto.")

        if not mensaje.strip():
            return {
                "tipo_entrada": "texto",
                "componente": "NLP y chatbot",
                "intencion_nlp": None,
                "intencion_reglas": None,
                "respuesta": "Por favor, escribe una consulta."
            }

        intencion_nlp = None
        if self.clasificador_nlp is not None:
            intencion_nlp = str(self.clasificador_nlp.predecir(mensaje))

        intencion_reglas = self.chatbot.detector.detectar_intencion(mensaje)
        respuesta = self.chatbot.responder(mensaje)

        decision = self.analizar_solicitud("texto")
        estrategia = self.determinar_estrategia(
            intencion_nlp, intencion_reglas
        )
        decision.update({
            "intencion_nlp": intencion_nlp,
            "intencion_reglas": intencion_reglas,
            "estrategia": estrategia,
            "coinciden": estrategia == "coincidencia"
        })

        return {
            "tipo_entrada": "texto",
            "componente": decision["componente"],
            "intencion_nlp": intencion_nlp,
            "intencion_reglas": intencion_reglas,
            "estrategia": estrategia,
            "respuesta": respuesta
        }

    def procesar_imagen(self, ruta_imagen):
        imagen = Path(ruta_imagen)

        if not imagen.is_file():
            raise FileNotFoundError(f"Imagen no encontrada: {imagen}")

        if imagen.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            raise ValueError("Formato no permitido. Usa JPG o PNG.")

        if self.chatbot.clasificador_visual is None:
            raise RuntimeError("El modelo CNN no está configurado.")

        respuesta = self.chatbot.responder_imagen(str(imagen))
        registro = self.chatbot.obtener_historial()[-1]
        entidades = registro["entidades"]

        decision = self.analizar_solicitud("imagen")
        decision.update({
            "estrategia": "clasificacion_visual",
            "categoria": entidades["categoria"]
        })

        return {
            "tipo_entrada": "imagen",
            "componente": decision["componente"],
            "categoria": entidades["categoria"],
            "confianza": entidades["confianza"],
            "respuesta": respuesta
        }

    def obtener_historial(self):
        return self.chatbot.obtener_historial()
