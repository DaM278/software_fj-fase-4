class ErrorSistemaFJ(Exception):
    """Excepción base para todos los errores de Software FJ."""


class ErrorValidacionDato(ErrorSistemaFJ):
    """Datos vacíos, formatos incorrectos o valores fuera de rango."""


class ErrorOperacionNoPermitida(ErrorSistemaFJ):
    """Acciones inválidas según el estado actual o duplicados."""


class ErrorDisponibilidadServicio(ErrorSistemaFJ):
    """Servicio inactivo, sin stock o con parámetros incompatibles."""


class ErrorCalculoFinanciero(ErrorSistemaFJ):
    """Errores en tarifas, descuentos, impuestos o totales."""