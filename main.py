"""
Proyecto Python y Mysql por Consola
- Abrir un asistente
- Login o registro
- Si elegimos registro, creara un usuario en BBDD
- Si elegimos login, identifica al usuario y nos pregunta
"""
from usuarios import acciones

print("""
Acciones disponibles:
    - Registro (1)
    - Login (2)
""")

hazel = acciones.Acciones()

accion = input("¿Que quiere hacer?: ")

if accion == "1":
   hazel.registro()

elif accion == "2":
   hazel.login()
   