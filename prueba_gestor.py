from excepciones import ErrorSistemaFJ
from gestor import GestorSoftwareFJ
from modelos import Cliente, Reserva, ReservaSala

gestor = GestorSoftwareFJ()

try:
    c1 = Cliente("c01", "Sofía Méndez", "sofia@correo.com", "3112223344")
    s1 = ReservaSala("s01", "Sala Reuniones", 40000, capacidad_max=8)
    gestor.registrar_cliente(c1)
    gestor.registrar_servicio(s1)

    r1 = Reserva("r01", c1, s1, duracion_horas=2, cantidad_extra=4)
    gestor.crear_y_procesar_reserva(r1)
    print("OK:", r1.describir())

    # Intentar registrar cliente con el mismo ID (debe fallar y quedar en el log)
    gestor.registrar_cliente(c1)
except ErrorSistemaFJ as e:
    print("Error controlado:", e)