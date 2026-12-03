from excepciones import ErrorSistemaFJ
from gestor import GestorSoftwareFJ
from modelos import (
    AlquilerEquipo,
    AsesoriaEspecializada,
    Cliente,
    Reserva,
    ReservaSala,
)


def ejecutar_simulacion() -> None:
    gestor = GestorSoftwareFJ()
    resumen = []

    def ejecutar_operacion(numero: int, descripcion: str, accion) -> None:
        try:
            detalle = accion()
            resumen.append((numero, "ÉXITO", descripcion, str(detalle)))
        except ErrorSistemaFJ as exc:
            resumen.append((numero, "ERROR CONTROLADO", descripcion, str(exc)))

    # 1. Cliente válido
    ejecutar_operacion(
        1,
        "Registrar cliente válido (C01)",
        lambda: gestor.registrar_cliente(
            Cliente("C01", "Laura Gómez", "laura@correo.com", "3001234567")
        ).describir(),
    )

    # 2. Cliente inválido (correo sin formato válido)
    ejecutar_operacion(
        2,
        "Intentar registrar cliente con correo inválido",
        lambda: gestor.registrar_cliente(
            Cliente("C02", "Carlos Ruiz", "correo_invalido", "3109876543")
        ).describir(),
    )

    # 3. Segundo cliente válido
    ejecutar_operacion(
        3,
        "Registrar segundo cliente válido (C03)",
        lambda: gestor.registrar_cliente(
            Cliente("C03", "Andrés Pérez", "andres.perez@empresa.co", "3204567890")
        ).describir(),
    )

    # 4. Servicio válido: Reserva de sala
    sala_juntas = None

    def op_crear_sala():
        nonlocal sala_juntas
        sala_juntas = ReservaSala("S01", "Sala Ejecutiva A", 80000, capacidad_max=10)
        return gestor.registrar_servicio(sala_juntas).describir()

    ejecutar_operacion(4, "Crear servicio ReservaSala válido (S01)", op_crear_sala)

    # 5. Servicio válido: Alquiler de equipo
    equipo_laptop = None

    def op_crear_equipo():
        nonlocal equipo_laptop
        equipo_laptop = AlquilerEquipo("S02", "Portátil Ingeniería", 25000, stock_unidades=5)
        return gestor.registrar_servicio(equipo_laptop).describir()

    ejecutar_operacion(5, "Crear servicio AlquilerEquipo válido (S02)", op_crear_equipo)

    # 6. Servicio válido: Asesoría especializada
    asesoria_cloud = None

    def op_crear_asesoria():
        nonlocal asesoria_cloud
        asesoria_cloud = AsesoriaEspecializada(
            "S03", "Consultoría Arquitectura", 120000, "Cloud & DevOps"
        )
        return gestor.registrar_servicio(asesoria_cloud).describir()

    ejecutar_operacion(6, "Crear servicio AsesoriaEspecializada válido (S03)", op_crear_asesoria)

    # 7. Servicio inválido (tarifa negativa)
    ejecutar_operacion(
        7,
        "Intentar crear servicio con tarifa inválida",
        lambda: gestor.registrar_servicio(
            AlquilerEquipo("S04", "Proyector", -10000, stock_unidades=2)
        ).describir(),
    )

    # 8. Reserva exitosa con descuento e impuesto (variante de cálculo de costos)
    ejecutar_operacion(
        8,
        "Crear y confirmar reserva de sala con descuento e impuesto (R01)",
        lambda: gestor.crear_y_procesar_reserva(
            Reserva(
                id_reserva="R01",
                cliente=gestor.clientes[0],
                servicio=sala_juntas,
                duracion_horas=3,
                cantidad_extra=8,
                descuento_pct=10.0,
                impuesto_pct=19.0,
            )
        ).describir(),
    )

    # 9. Reserva exitosa de asesoría sin descuento
    ejecutar_operacion(
        9,
        "Crear y confirmar reserva de asesoría (R02)",
        lambda: gestor.crear_y_procesar_reserva(
            Reserva(
                id_reserva="R02",
                cliente=gestor.clientes[1],
                servicio=asesoria_cloud,
                duracion_horas=2,
                cantidad_extra=1,
            )
        ).describir(),
    )

    # 10. Reserva fallida por exceder stock del equipo
    ejecutar_operacion(
        10,
        "Intentar reservar más equipos de los disponibles",
        lambda: gestor.crear_y_procesar_reserva(
            Reserva(
                id_reserva="R03",
                cliente=gestor.clientes[0],
                servicio=equipo_laptop,
                duracion_horas=4,
                cantidad_extra=20,
            )
        ).describir(),
    )

    # 11. Cancelar reserva existente (R02)
    ejecutar_operacion(
        11,
        "Cancelar reserva R02",
        lambda: (gestor.cancelar_reserva("R02"), "Reserva R02 cancelada")[1],
    )

    # 12. Operación inválida: confirmar una reserva ya cancelada
    ejecutar_operacion(
        12,
        "Intentar confirmar reserva R02 ya cancelada",
        lambda: gestor.reservas[1].confirmar(),
    )

    print("\n=== SIMULACIÓN SISTEMA SOFTWARE FJ (12 OPERACIONES) ===")
    for num, estado, desc, detalle in resumen:
        print(f"#{num:02d} | {estado:<18} | {desc}\n     -> {detalle}")


if __name__ == "__main__":
    ejecutar_simulacion()