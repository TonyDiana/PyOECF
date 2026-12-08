# -*- coding: utf-8 *-*
"""
    :Propósito:
        Este ``__init__`` hace las veces de un **MNS** (*Module Name Server*)
        de la biblioteca **OECF**, de la suite Foto: lo que comparten PyOECF
        y FE a través del JSON del estudio. Ofrece lo común (claves de los
        grupos, versión del formato, textos y utilidades de «common») y el
        Mediador que usa FE para leer el estudio. Se invoca con:

        ``from bib import oecf``

    :Autor:     Tony Diana
    :Versión:   26.11.24
"""

# cSpell:ignore kmed, kres, oecf

__all__ = ["estado_version", "ident_toma", "KES", "KFR", "KI", "KMA", "KMED",
           "KP", "KRES", "MARCADORES_INCIDENCIA", "marcadores_incidencia",
           "Mediador", "MediadorTonal", "partes_version", "texto_iso", "texto_zona",
           "TEXTOS_INCIDENCIA_ES", "TEXTOS_LADO", "TXT_DONDE", "TXT_Y",
           "version_formato", "zona_tercio"]

# --- Paquete propio
from .src.common import (KES, KFR, KI, KMA, KMED, KP, KRES,
                         MARCADORES_INCIDENCIA, TEXTOS_INCIDENCIA_ES,
                         TEXTOS_LADO, TXT_DONDE, TXT_Y, estado_version,
                         ident_toma, marcadores_incidencia, partes_version,
                         texto_iso, texto_zona, version_formato, zona_tercio)
from .src.fe_mediator import Mediador
from .src.tonal_mediator import Mediador as MediadorTonal
