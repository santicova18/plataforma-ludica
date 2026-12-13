"""Lógica de negocio para el ingreso de los docentes."""

from sqlmodel import Session, select

from app.modelos import Docente
from app.servicios.seguridad import generar_hash, verificar_contrasena


def buscar_docente(sesion: Session, usuario: str) -> Docente | None:
    """Busca un docente por su nombre de usuario."""
    return sesion.exec(select(Docente).where(Docente.usuario == usuario)).first()


def crear_docente(sesion: Session, usuario: str, contrasena: str) -> Docente:
    """Crea o actualiza el docente con la contraseña protegida."""
    docente = buscar_docente(sesion, usuario)
    if docente is None:
        docente = Docente(usuario=usuario, hash_contrasena=generar_hash(contrasena))
    else:
        docente.hash_contrasena = generar_hash(contrasena)
    sesion.add(docente)
    sesion.commit()
    sesion.refresh(docente)
    return docente


def autenticar(sesion: Session, usuario: str, contrasena: str) -> Docente | None:
    """Devuelve el docente si las credenciales son correctas."""
    docente = buscar_docente(sesion, usuario)
    if docente is None:
        return None
    if not verificar_contrasena(contrasena, docente.hash_contrasena):
        return None
    return docente
