from __future__ import annotations

import logging


def configurar_logging(nivel: str = "INFO") -> None:
    logger_raiz = logging.getLogger()
    if logger_raiz.handlers:
        return

    nivel_resuelto = getattr(logging, nivel.upper(), logging.INFO)
    logging.basicConfig(
        level=nivel_resuelto,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

