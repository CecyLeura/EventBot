import os
from pathlib import Path

class ConfiguracionDespliegue:
    def __init__(self, ruta_proyecto=None):
        self.ruta_proyecto = Path(
            ruta_proyecto or Path(__file__).resolve().parent.parent
        ).resolve()

        self.ruta_modelo_nlp = Path(os.getenv(
            "EVENTBOT_MODELO_NLP",
            str(self.ruta_proyecto / "modelos/clasificador_intenciones_v2.joblib")
        ))

        self.ruta_modelo_cnn = Path(os.getenv(
            "EVENTBOT_MODELO_CNN",
            str(self.ruta_proyecto / "modelos/efficientnetb0_mejor.keras")
        ))

    def verificar_modelos(self):
        return {
            "modelo_nlp": self.ruta_modelo_nlp.is_file(),
            "modelo_cnn": self.ruta_modelo_cnn.is_file()
        }
