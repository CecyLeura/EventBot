"""API REST de EventBot - Salon Destellos."""

import os
import uuid
import tempfile
import logging
from pathlib import Path
from threading import RLock

from flask import Flask, jsonify, request
from PIL import Image, UnidentifiedImageError

from src.fabrica_agente import crear_agente

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

logging.basicConfig(level=logging.INFO)

# Agentes por sesion; en esta primera version
# se mantienen en memoria del servidor.
sesiones = {}
candado = RLock()
MAX_SESIONES = 20


def obtener_agente(session_id):
    if not session_id:
        session_id = str(uuid.uuid4())

    with candado:
        if session_id not in sesiones:
            if len(sesiones) >= MAX_SESIONES:
                raise RuntimeError(
                    "Limite temporal de sesiones alcanzado."
                )
            sesiones[session_id] = crear_agente()

        return session_id, sesiones[session_id]


@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "servicio": "EventBot API",
        "version": "1.0"
    })


@app.post("/api/chat")
def chat():
    datos = request.get_json(silent=True) or {}
    mensaje = datos.get("mensaje")
    session_id = datos.get("session_id")

    if not isinstance(mensaje, str) or not mensaje.strip():
        return jsonify({
            "error": "Escribe una consulta valida."
        }), 400

    if len(mensaje) > 2000:
        return jsonify({
            "error": "La consulta supera el limite permitido."
        }), 400

    if session_id is not None and (
        not isinstance(session_id, str) or len(session_id) > 100
    ):
        return jsonify({"error": "Sesion invalida."}), 400

    try:
        session_id, agente = obtener_agente(session_id)

        with candado:
            resultado = agente.procesar_texto(mensaje)

        return jsonify({
            "session_id": session_id,
            **resultado
        })

    except Exception:
        app.logger.exception("Error en consulta textual")
        return jsonify({
            "error": "No fue posible procesar la consulta."
        }), 500


@app.post("/api/image")
def image():
    archivo = request.files.get("imagen")
    session_id = request.form.get("session_id") or None

    if archivo is None or not archivo.filename:
        return jsonify({"error": "Falta la imagen."}), 400

    if Path(archivo.filename).suffix.lower() not in {
        ".jpg", ".jpeg", ".png"
    }:
        return jsonify({
            "error": "Solo se admiten JPG y PNG."
        }), 400

    if session_id is not None and len(session_id) > 100:
        return jsonify({"error": "Sesion invalida."}), 400

    ruta_temporal = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=Path(archivo.filename).suffix.lower(),
            delete=False
        ) as temporal:
            ruta_temporal = Path(temporal.name)
            archivo.save(temporal)

        # Validacion del contenido real de la imagen
        with Image.open(ruta_temporal) as img:
            if img.format not in {"JPEG", "PNG"}:
                return jsonify({
                    "error": "Contenido de imagen no valido."
                }), 400
            img.verify()

        session_id, agente = obtener_agente(session_id)

        with candado:
            resultado = agente.procesar_imagen(
                str(ruta_temporal)
            )

        return jsonify({
            "session_id": session_id,
            **resultado
        })

    except (UnidentifiedImageError, OSError, ValueError):
        return jsonify({
            "error": "No se pudo leer la fotografia."
        }), 400

    except Exception:
        app.logger.exception("Error en clasificacion visual")
        return jsonify({
            "error": "No fue posible clasificar la imagen."
        }), 500

    finally:
        if ruta_temporal is not None:
            ruta_temporal.unlink(missing_ok=True)


@app.errorhandler(413)
def archivo_grande(error):
    return jsonify({
        "error": "La imagen supera el limite de 5 MB."
    }), 413


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=False
    )
