import logging
from pathlib import Path


def configurar_logger(nombre_archivo: str = "software_fj.log") -> logging.Logger:
    """Configura y devuelve el logger que escribe eventos y errores en archivo."""
    ruta_log = Path(__file__).resolve().parent / nombre_archivo
    logger = logging.getLogger("SoftwareFJ")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        formato = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        manejador_archivo = logging.FileHandler(ruta_log, mode="a", encoding="utf-8")
        manejador_archivo.setFormatter(formato)
        logger.addHandler(manejador_archivo)

    return logger