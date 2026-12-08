# -*- coding: utf-8 *-*
"""
    :Propósito: Mediador entre PyOECF y Tonal: quien lo usa le da la ruta del
                JSON del estudio (el archivo, no la carpeta); el mediador lo
                lee, comprueba la versión (que fija él) y entrega solo la luz:
                la curva (tercioEV, revelador) y la zona de la Z-V. No entrega
                señal/ruido, incidencias ni la medida. Solo depende de la
                librería estándar y de common: nunca de otros paquetes de
                PyOECF
    :Autor:     Tony Diana
    :Versión:   26.11.29
"""

# cSpell:ignore kes, kmed, kres, oecf, tercio

__all__ = ["Mediador"]

# --- Bibliotecas estándar Python
import json
from pathlib import Path

# --- Bibliotecas internas
from .common import (KES, KMED, KRES, estado_version, partes_version,
                     version_formato)

# --- Versión del formato del JSON que sabe leer este mediador (MAYOR.MENOR).
#     Si el formato sube de MAYOR, hay que revisar a mano que Tonal lo lea bien
VERSION_LEE = "2.1"


#
class Mediador(object):
    """
    Lee el JSON del estudio para Tonal, que solo necesita la luz.

    El constructor solo guarda la ruta: no abre nada. El JSON se lee la
    primera vez que se pide el ``estado`` o un dato, y no se vuelve a leer.

    Reglas de versión (ver ``KES``): un MAYOR superior a ``VERSION_LEE`` es
    ``KMED.VERSION_NUEVA``; uno inferior, ``VERSION_ANTIGUA``; el mismo MAYOR
    con otro MENOR se acepta, ignorando las claves que no se conozcan.
    ``KMED.SIN_CURVA``: el JSON es válido, pero ningún tercio tiene
    ``revelador`` medido. Con cualquier estado distinto de ``KMED.OK`` la
    curva sale vacía y ``zonaZV``, None.
    """

    __slots__ = ["__curva", "__estado", "__path", "__zonaZV"]

    #
    def __init__(self, path: str | Path) -> None:
        """
        Guarda la ruta del JSON del estudio (el archivo). No abre ningún
        archivo.
        """
        partes_version(VERSION_LEE)
        self.__path = Path(path)
        self.__estado: str | None = None
        self.__curva: tuple[tuple[float, float], ...] = ()
        self.__zonaZV: int | None = None

    # region Propiedades públicas

    #
    @property
    def curva(self) -> tuple[tuple[float, float], ...]:
        """
        Pares (tercioEV, revelador) ordenados por tercioEV, solo de los
        tercios con revelador medido. Vacía si el estado no es
        ``KMED.OK``. Lee el archivo la primera vez que se pide.
        """
        self.__cargar()
        return self.__curva

    #
    @property
    def estado(self) -> str:
        """
        Estado de la lectura (un ``KMED.*``). Lee el archivo la primera vez
        que se pide.
        """
        self.__cargar()
        return self.__estado or KMED.ILEGIBLE

    #
    @property
    def path(self) -> Path:
        """ Ruta del JSON, como Path. """
        return self.__path

    #
    @property
    def zonaZV(self) -> int | None:
        """
        Número de la zona de la Z-V (resultados.constantes.zonaZV). None si
        el estado no es ``KMED.OK``. Lee el archivo la primera vez que se
        pide.
        """
        self.__cargar()
        return self.__zonaZV

    # endregion Propiedades públicas

    # region Métodos privados

    #
    def __cargar(self) -> None:
        """
        Lee el JSON una sola vez y fija el estado y los datos. Si no es
        ``KMED.OK``, no guarda ningún dato.
        """
        if self.__estado is not None:
            return

        # --- ¿Existe y es un archivo?
        if not self.__path.exists():
            self.__estado = KMED.NO_EXISTE
            return
        if not self.__path.is_file():
            self.__estado = KMED.ILEGIBLE
            return

        # --- Leerlo y comparar la versión; un MENOR distinto se acepta
        try:
            datos = json.loads(
                self.__path.read_text(encoding=KES.CODIFICACION))
            estado = estado_version(
                version_formato(datos), VERSION_LEE, True)
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            # JSON mal formado, no se puede leer, o sin versión del formato
            self.__estado = KMED.ILEGIBLE
            return
        if estado != KMED.OK:
            self.__estado = estado
            return

        # --- La curva y la Z-V; algo con otra forma es JSON ilegible
        try:
            curva, zona = self.__extraer(datos)
        except (KeyError, TypeError, ValueError, AttributeError):
            self.__estado = KMED.ILEGIBLE
            return
        if not curva:
            self.__estado = KMED.SIN_CURVA
            return
        self.__curva = curva
        self.__zonaZV = zona
        self.__estado = KMED.OK

    #
    @staticmethod
    def __extraer(datos: dict) -> tuple[tuple[tuple[float, float], ...],
                                        int | None]:
        """
        Curva y zona de la Z-V de un JSON ya leído: los pares
        (tercioEV, revelador) sin nulos, ordenados por tercioEV, y la zona
        (None si no la trae). Sin resultados o sin curva, la curva sale
        vacía.
        """
        resultados = datos.get(KES.RESULTADOS)
        if not resultados:
            return (), None
        puntos = resultados.get(KRES.J_CURVA) or []
        pares = [(float(p[KRES.J_TERCIO]), float(p[KRES.J_REVELADOR]))
                 for p in puntos if p.get(KRES.J_REVELADOR) is not None]
        pares.sort()
        zona = (resultados.get(KRES.J_CONSTANTES) or {}).get(
            KRES.CONST_ZONA_ZV)
        return tuple(pares), (None if zona is None else int(zona))

    # endregion Métodos privados
