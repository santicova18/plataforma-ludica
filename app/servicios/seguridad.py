"""Utilidades de seguridad para las contraseñas de los docentes."""

import hashlib
import hmac
import os

ITERACIONES = 600_000
ALGORITMO = "sha256"
TAMANO_SAL = 16


def generar_hash(contrasena: str) -> str:
    """Genera un hash PBKDF2-HMAC-SHA256 con sal aleatoria."""
    sal = os.urandom(TAMANO_SAL)
    derivada = hashlib.pbkdf2_hmac(ALGORITMO, contrasena.encode("utf-8"), sal, ITERACIONES)
    return f"{ITERACIONES}${sal.hex()}${derivada.hex()}"


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Compara una contraseña con el hash guardado en tiempo constante."""
    try:
        iteraciones_texto, sal_texto, hash_texto = hash_guardado.split("$")
        iteraciones = int(iteraciones_texto)
        sal = bytes.fromhex(sal_texto)
        esperado = bytes.fromhex(hash_texto)
    except (ValueError, AttributeError):
        return False
    derivada = hashlib.pbkdf2_hmac(ALGORITMO, contrasena.encode("utf-8"), sal, iteraciones)
    return hmac.compare_digest(derivada, esperado)
