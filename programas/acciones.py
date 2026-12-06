import datetime
import programas.programa as modeloPrograma


class AccionesProgramas:

    def esCalidad(self, usuario):
        rol_calidad = 6  # id del rol Aseguramiento de Calidad en la tabla roles
        return usuario[-1] == rol_calidad

    def pedirFecha(self, mensaje):
        while True:
            texto = input(mensaje)
            try:
                return datetime.datetime.strptime(texto, "%Y-%m-%d").date()
            except ValueError:
                print("Fecha no válida, usa el formato AAAA-MM-DD (ejemplo 2026-12-31)")

    def programasFormacion(self, usuario):
        print("""
        Programas de formación:
        - Subir programa (1)
        - Listar programas (2)
        - Volver (3)
        """)
        accion = input("¿Que quieres hacer?: ")

        if accion == "1":
            self.subirPrograma(usuario)
        elif accion == "2":
            self.listarProgramas()
        elif accion == "3":
            return
        else:
            print("Opción no válida")

    def subirPrograma(self, usuario):
        if not self.esCalidad(usuario):
            print("\nNo tienes permiso para subir programas")
            return

        print("\nOk!! Vamos a subir un programa...")

        idPrograma = input("Digita el código del programa: ")
        nombrePrograma = input("¿Cual es el nombre del programa?: ")
        duracion = input("Digita la duración (horas): ")
        print("Modalidad: Presencial (1), Virtual (2), A distancia (3)")
        opcion = input("Digita la modalidad: ")
        idArea_FK = input("Digita el id del centro de formación: ")

        modalidades = {"1": "Presencial", "2": "Virtual", "3": "A distancia"}
        if opcion not in modalidades:
            print("\nModalidad no válida")
            return

        programa = modeloPrograma.Programa(idPrograma, nombrePrograma, duracion, modalidades[opcion], idArea_FK)
        registro = programa.registrar()

        if registro[0] >= 1:
            print(f"\nPerfecto el programa {registro[1].nombrePrograma} quedó registrado")
        else:
            print("\nNo se registró el programa correctamente!!")

    def listarProgramas(self):
        buscar = input("Escribe parte del nombre para buscar (Enter para ver todos): ")

        programa = modeloPrograma.Programa('', '', '', '', '')
        lista = programa.listar(buscar)

        if not lista:
            print("\nNo hay programas para mostrar")
            return

        print("\nCódigo | Nombre | Modalidad")
        for fila in lista:
            print(f"{fila[0]} | {fila[1]} | {fila[2]}")
        print(f"\nTotal: {len(lista)} programas")

    def registroCalificado(self, usuario):
        print("""
        Registro calificado:
        - Agregar registro calificado (1)
        - Listar registros calificados (2)
        - Volver (3)
        """)
        accion = input("¿Que quieres hacer?: ")

        if accion == "1":
            self.agregarRegistroCalificado(usuario)
        elif accion == "2":
            self.listarRegistrosCalificados()
        elif accion == "3":
            return
        else:
            print("Opción no válida")

    def agregarRegistroCalificado(self, usuario):
        if not self.esCalidad(usuario):
            print("\nNo tienes permiso para agregar registros calificados")
            return

        print("\nOk!! Vamos a agregar un registro calificado...")

        idPrograma_FK = input("Digita el código del programa: ")
        codigo = input("Digita el número del registro calificado: ")
        fechaInicio = self.pedirFecha("Fecha de inicio (AAAA-MM-DD): ")
        fechaFin = self.pedirFecha("Fecha de fin (AAAA-MM-DD): ")

        if fechaFin <= fechaInicio:
            print("\nLa fecha de fin debe ser posterior a la de inicio")
            return

        registroCal = modeloPrograma.RegistroCalificado(codigo, idPrograma_FK, fechaInicio, fechaFin)
        registro = registroCal.registrar()

        if registro[0] >= 1:
            print("\nPerfecto el registro calificado quedó guardado")
            print(f"Fecha de renovación: {registro[2][0]}")
            print(f"Primera autoevaluación: {registro[2][1]}")
            print(f"Segunda autoevaluación: {registro[2][2]}")
        else:
            print("\nNo se guardó el registro calificado!!")

    def listarRegistrosCalificados(self):
        registroCal = modeloPrograma.RegistroCalificado('', '', '', '')
        lista = registroCal.listar()

        if not lista:
            print("\nNo hay registros calificados")
            return

        for fila in lista:
            print(f"\nRegistro {fila[0]} - {fila[1]}")
            print(f"  Inicio: {fila[2]}  Fin: {fila[3]}")
            print(f"  Renovación: {fila[4]}")
            print(f"  1.ª autoevaluación: {fila[5]}  2.ª autoevaluación: {fila[6]}")
