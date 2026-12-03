from abc import ABC, abstractmethod
from datetime import datetime
import re
from excepciones import ErrorValidacionDato


class Entidad(ABC):
    """Clase abstracta base para entidades generales del sistema."""

    def __init__(self, id_entidad: str) -> None:
        if not isinstance(id_entidad, str) or not id_entidad.strip():
            raise ErrorValidacionDato("El ID de la entidad no puede estar vacío.")
        self._id = id_entidad.strip().upper()
        self._fecha_creacion = datetime.now()

    @property
    def id(self) -> str:
        return self._id

    @property
    def fecha_creacion(self) -> datetime:
        return self._fecha_creacion

    @abstractmethod
    def describir(self) -> str:
        """Devuelve una descripción legible de la entidad."""


class Cliente(Entidad):
    """Representa un cliente con datos encapsulados y validaciones estrictas."""

    def __init__(self, id_cliente: str, nombre: str, correo: str, telefono: str) -> None:
        super().__init__(id_cliente)
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise ErrorValidacionDato("El nombre del cliente debe tener al menos 3 caracteres.")
        self._nombre = valor.strip()

    @property
    def correo(self) -> str:
        return self._correo

    @correo.setter
    def correo(self, valor: str) -> None:
        patron = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
        if not isinstance(valor, str) or not re.match(patron, valor.strip()):
            raise ErrorValidacionDato(f"Correo electrónico inválido: '{valor}'.")
        self._correo = valor.strip().lower()

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, valor: str) -> None:
        limpio = re.sub(r"[\s\-()]", "", str(valor))
        if not limpio.isdigit() or not (7 <= len(limpio) <= 15):
            raise ErrorValidacionDato(f"Teléfono inválido: '{valor}'. Debe tener entre 7 y 15 dígitos.")
        self._telefono = limpio

    def describir(self) -> str:
        return (
            f"Cliente [{self.id}] - {self.nombre} | "
            f"Correo: {self.correo} | Tel: {self.telefono}"
        )
   from excepciones import (
    ErrorCalculoFinanciero,
    ErrorDisponibilidadServicio,
    ErrorValidacionDato,
)


class Servicio(Entidad, ABC):
    """Clase abstracta para los servicios que ofrece Software FJ."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio)
        if not isinstance(nombre, str) or not nombre.strip():
            raise ErrorValidacionDato("El nombre del servicio es obligatorio.")
        if not isinstance(tarifa_base, (int, float)) or tarifa_base <= 0:
            raise ErrorValidacionDato("La tarifa base debe ser un número mayor que cero.")

        self._nombre = nombre.strip()
        self._tarifa_base = float(tarifa_base)
        self._disponible = bool(disponible)

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def tarifa_base(self) -> float:
        return self._tarifa_base

    @property
    def disponible(self) -> bool:
        return self._disponible

    @disponible.setter
    def disponible(self, estado: bool) -> None:
        self._disponible = bool(estado)

    @abstractmethod
    def validar_parametros(self, duracion_horas: int, extra: int = 1) -> None:
        """Valida duración y parámetros específicos de cada tipo de servicio."""

    @abstractmethod
    def calcular_subtotal(self, duracion_horas: int, extra: int = 1) -> float:
        """Calcula el costo base según la lógica del servicio."""

    def calcular_costo(
        self,
        duracion_horas: int,
        extra: int = 1,
        descuento_pct: float = 0.0,
        impuesto_pct: float = 0.0,
    ) -> float:
        """Calcula el costo total con soporte para descuento e impuesto opcionales."""
        try:
            if not self._disponible:
                raise ErrorDisponibilidadServicio(
                    f"El servicio '{self._nombre}' no está disponible."
                )

            self.validar_parametros(duracion_horas, extra)

            if not (0 <= descuento_pct < 100):
                raise ErrorCalculoFinanciero("El descuento debe estar entre 0 y 99.9%.")
            if not (0 <= impuesto_pct <= 100):
                raise ErrorCalculoFinanciero("El impuesto debe estar entre 0 y 100%.")

            subtotal = self.calcular_subtotal(duracion_horas, extra)
            con_descuento = subtotal * (1 - descuento_pct / 100.0)
            total = con_descuento * (1 + impuesto_pct / 100.0)
            return round(total, 2)
        except ErrorValidacionDato:
            raise
        except ErrorDisponibilidadServicio:
            raise
        except ErrorCalculoFinanciero:
            raise
        except Exception as exc:
            raise ErrorCalculoFinanciero(
                "Error inesperado al calcular el costo del servicio."
            ) from exc


class ReservaSala(Servicio):
    """Servicio de reserva de salas."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        capacidad_max: int,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        if not isinstance(capacidad_max, int) or capacidad_max <= 0:
            raise ErrorValidacionDato("La capacidad máxima debe ser un entero positivo.")
        self.capacidad_max = capacidad_max

    def validar_parametros(self, duracion_horas: int, extra: int = 1) -> None:
        if not isinstance(duracion_horas, int) or not (1 <= duracion_horas <= 12):
            raise ErrorValidacionDato("La reserva de sala debe durar entre 1 y 12 horas.")
        if not isinstance(extra, int) or not (1 <= extra <= self.capacidad_max):
            raise ErrorValidacionDato(
                f"Asistentes ({extra}) fuera de rango para '{self.nombre}' (máx. {self.capacidad_max})."
            )

    def calcular_subtotal(self, duracion_horas: int, extra: int = 1) -> float:
        recargo = 1.15 if extra > (self.capacidad_max * 0.7) else 1.0
        return self.tarifa_base * duracion_horas * recargo

    def describir(self) -> str:
        estado = "Disponible" if self.disponible else "No disponible"
        return (
            f"Sala [{self.id}] {self.nombre} | Tarifa/h: ${self.tarifa_base:,.2f} | "
            f"Capacidad: {self.capacidad_max} | {estado}"
        )


class AlquilerEquipo(Servicio):
    """Servicio de alquiler de equipos."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        stock_unidades: int,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        if not isinstance(stock_unidades, int) or stock_unidades <= 0:
            raise ErrorValidacionDato("El stock debe ser un entero positivo.")
        self.stock_unidades = stock_unidades

    def validar_parametros(self, duracion_horas: int, extra: int = 1) -> None:
        if not isinstance(duracion_horas, int) or not (1 <= duracion_horas <= 72):
            raise ErrorValidacionDato("El alquiler de equipos debe ser entre 1 y 72 horas.")
        if not isinstance(extra, int) or not (1 <= extra <= self.stock_unidades):
            raise ErrorValidacionDato(
                f"Cantidad ({extra}) supera el stock ({self.stock_unidades}) de '{self.nombre}'."
            )

    def calcular_subtotal(self, duracion_horas: int, extra: int = 1) -> float:
        return self.tarifa_base * duracion_horas * extra

    def describir(self) -> str:
        estado = "Disponible" if self.disponible else "No disponible"
        return (
            f"Equipo [{self.id}] {self.nombre} | Tarifa/h/ud: ${self.tarifa_base:,.2f} | "
            f"Stock: {self.stock_unidades} | {estado}"
        )


class AsesoriaEspecializada(Servicio):
    """Servicio de asesorías especializadas."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        especialidad: str,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        if not isinstance(especialidad, str) or not especialidad.strip():
            raise ErrorValidacionDato("La especialidad es obligatoria.")
        self.especialidad = especialidad.strip()

    def validar_parametros(self, duracion_horas: int, extra: int = 1) -> None:
        if not isinstance(duracion_horas, int) or not (1 <= duracion_horas <= 40):
            raise ErrorValidacionDato("La asesoría debe durar entre 1 y 40 horas.")
        if not isinstance(extra, int) or not (1 <= extra <= 10):
            raise ErrorValidacionDato("El número de sesiones/consultores debe estar entre 1 y 10.")

    def calcular_subtotal(self, duracion_horas: int, extra: int = 1) -> float:
        return self.tarifa_base * duracion_horas * extra

    def describir(self) -> str:
        estado = "Disponible" if self.disponible else "No disponible"
        return (
            f"Asesoría [{self.id}] {self.nombre} ({self.especialidad}) | "
            f"Tarifa/h: ${self.tarifa_base:,.2f} | {estado}"
        )
    class Reserva(Entidad):
    """Integra cliente, servicio, duración, estado y ciclo de vida con excepciones."""

    def __init__(
        self,
        id_reserva: str,
        cliente: Cliente,
        servicio: Servicio,
        duracion_horas: int,
        cantidad_extra: int = 1,
        descuento_pct: float = 0.0,
        impuesto_pct: float = 0.0,
    ) -> None:
        super().__init__(id_reserva)
        if not isinstance(cliente, Cliente):
            raise ErrorValidacionDato("Se requiere un objeto Cliente válido.")
        if not isinstance(servicio, Servicio):
            raise ErrorValidacionDato("Se requiere un objeto Servicio válido.")

        self.cliente = cliente
        self.servicio = servicio
        self.duracion_horas = duracion_horas
        self.cantidad_extra = cantidad_extra
        self.estado = "PENDIENTE"
        self.total_calculado = servicio.calcular_costo(
            duracion_horas=duracion_horas,
            extra=cantidad_extra,
            descuento_pct=descuento_pct,
            impuesto_pct=impuesto_pct,
        )
def confirmar(self) -> None:
        if self.estado == "CANCELADA":
            raise is not defined(
                f"No se puede confirmar la reserva {self.id}: ya está cancelada."
            )
        if self.estado == "CONFIRMADA":
            raise ErrorOperacionNoPermitida(
                f"La reserva {self.id} ya se encuentra confirmada."
            )
        if not self.servicio.disponible:
            raise ErrorDisponibilidadServicio(
                f"El servicio {self.servicio.nombre} ya no está disponible."
            )
        self.estado = "CONFIRMADA"

    def cancelar(self) -> None:
        if self.estado == "CANCELADA":
            raise ErrorOperacionNoPermitida(
                f"La reserva {self.id} ya fue cancelada previamente."
            )
        self.estado = "CANCELADA"

    def describir(self) -> str:
        return (
            f"Reserva [{self.id}] | Estado: {self.estado} | Cliente: {self.cliente.nombre} | "
            f"Servicio: {self.servicio.nombre} | Duración: {self.duracion_horas}h | "
            f"Total: ${self.total_calculado:,.2f}"
        )




    