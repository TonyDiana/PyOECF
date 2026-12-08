# -*- coding: utf-8 *-*
"""
    :Propósito:

        **MNS** (*Module Name Server*) de las bibliotecas externas.
        Permite invocar cualquier elemento de la biblioteca con un simple:

        ``from bib import <<módulo>>``

    :Autor:     Tony Diana
    :Versión:   26.11.24
"""

# cSpell:ignore oecf

__all__ = ["oecf", "std"]

# --- OJO con el orden: oecf hace «from bib import std», así que std tiene
#     que estar ya cargado. oecf es la biblioteca OECF de la suite Foto
#     (Bibliotecas/Foto/OECF), que llega con src/_remotos/bib_slr.sh
from .std import std
from .foto import oecf
