from src.configuracion_despliegue import ConfiguracionDespliegue
from src.agente_inteligente import AgenteInteligente

def crear_agente(ruta_proyecto=None):
    config = ConfiguracionDespliegue(ruta_proyecto)
    estado = config.verificar_modelos()

    if not estado["modelo_nlp"]:
        raise FileNotFoundError(str(config.ruta_modelo_nlp))
    if not estado["modelo_cnn"]:
        raise FileNotFoundError(str(config.ruta_modelo_cnn))

    return AgenteInteligente(
        ruta_proyecto=str(config.ruta_proyecto),
        ruta_modelo_nlp=str(config.ruta_modelo_nlp),
        ruta_modelo_cnn=str(config.ruta_modelo_cnn)
    )
