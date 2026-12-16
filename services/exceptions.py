"""Excepciones de dominio compartidas entre servicios y routers."""


class RecursoNoEncontradoError(Exception):
    """El recurso solicitado no existe o no pertenece al usuario autenticado."""


class ConflictoEstadoError(Exception):
    """La operacion entra en conflicto con el estado actual o una unicidad."""


class SolicitudInvalidaError(Exception):
    """Los datos recibidos no cumplen una regla de negocio de entrada."""
