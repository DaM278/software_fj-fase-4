 from excepciones import ErrorValidacionDato
from modelos import Cliente

cliente_ok = Cliente("c01", "Ana Torres", "ana@ejemplo.com", "300 555 1234")
print(cliente_ok.describir())

try:
    Cliente("c02", "Jo", "correo_malo", "123")
except ErrorValidacionDato as e:
    print("Validación correcta, error detectado:", e)