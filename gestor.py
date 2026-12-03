from typing import List
from excepciones import (
    ErrorOperacionNoPermitida,
    ErrorSistemaFJ,
    ErrorValidacionDato,
)
from logger_config import configurar_logger
from modelos import Cliente, Reserva, Servicio


class GestorSoftwareFJ:
    """Gestiona clientes, servicios y reservas en memoria con logs y excepciones."""

    def __init__(self) -> None:
        self.clientes: List[Cliente] = []
        self.servicios: List[Servicio] = []
        self.reservas: List[Reserva] = []
        self.logger = configurar_logger()

    def registrar_cliente(self, cliente: Cliente) -> Cliente:
        try:
            if not isinstance(cliente, Cliente):
                raise ErrorValidacionDato("Solo se pueden registrar objetos de tipo Cliente.")
            if any(c.id == cliente.id for c in self.clientes):
                raise ErrorOperacionNoPermitida(
                    f"Ya existe un cliente registrado con el ID '{cliente.id}'."
                )
            self.clientes.append(cliente)
        except ErrorSistemaFJ as exc:
            self.logger.error(f"Error al registrar cliente: {exc}")
            raise
        else:
            self.logger.info(f"Cliente registrado: {cliente.describir()}")
            return cliente
        finally:
            self.logger.debug("Operación registrar_cliente finalizada.")

    def registrar_servicio(self, servicio: Servicio) -> Servicio:
        try:
            if not isinstance(servicio, Servicio):
                raise ErrorValidacionDato("Solo se pueden registrar objetos de tipo Servicio.")
            if any(s.id == servicio.id for s in self.servicios):
                raise ErrorOperacionNoPermitida(
                    f"Ya existe un servicio registrado con el ID '{servicio.id}'."
                )
            self.servicios.append(servicio)
        except ErrorSistemaFJ as exc:
            self.logger.error(f"Error al registrar servicio: {exc}")
            raise
        else:
            self.logger.info(f"Servicio registrado: {servicio.describir()}")
            return servicio
        finally:
            self.logger.debug("Operación registrar_servicio finalizada.")

    def crear_y_procesar_reserva(
        self, reserva: Reserva, confirmar_inmediato: bool = True
    ) -> Reserva:
        try:
            if not isinstance(reserva, Reserva):
                raise ErrorValidacionDato("Solo se pueden procesar objetos de tipo Reserva.")
            if not any(c.id == reserva.cliente.id for c in self.clientes):
                raise ErrorValidacionDato(
                    f"El cliente '{reserva.cliente.id}' no está registrado."
                )
            if not any(s.id == reserva.servicio.id for s in self.servicios):
                raise ErrorValidacionDato(
                    f"El servicio '{reserva.servicio.id}' no está registrado."
                )
            if any(r.id == reserva.id for r in self.reservas):
                raise ErrorOperacionNoPermitida(
                    f"Ya existe una reserva con el ID '{reserva.id}'."
                )

            if confirmar_inmediato:
                reserva.confirmar()

            self.reservas.append(reserva)
        except ErrorSistemaFJ as exc:
            self.logger.error(f"Error en reserva [{reserva.id}]: {exc}")
            raise
        except Exception as exc:
            encadenada = ErrorOperacionNoPermitida(
                f"Fallo inesperado al procesar la reserva [{reserva.id}]."
            ) from exc
            self.logger.exception(str(encadenada))
            raise encadenada
        else:
            self.logger.info(f"Reserva procesada: {reserva.describir()}")
            return reserva
        finally:
            self.logger.debug(f"Procesamiento de reserva [{reserva.id}] finalizado.")

    def cancelar_reserva(self, id_reserva: str) -> None:
        try:
            if not isinstance(id_reserva, str) or not id_reserva.strip():
                raise ErrorValidacionDato("El ID de reserva no puede estar vacío.")

            reserva = next(
                (r for r in self.reservas if r.id == id_reserva.strip().upper()),
                None,
            )
            if reserva is None:
                raise ErrorValidacionDato(
                    f"No se encontró ninguna reserva con el ID '{id_reserva}'."
                )

            reserva.cancelar()
        except ErrorSistemaFJ as exc:
            self.logger.error(f"Error al cancelar reserva: {exc}")
            raise
        else:
            self.logger.info(f"Reserva '{id_reserva.strip().upper()}' cancelada.")
        finally:
            self.logger.debug("Operación cancelar_reserva finalizada.")