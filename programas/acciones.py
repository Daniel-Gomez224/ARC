import datetime
import programas.programa as modeloPrograma
import usuarios.roles as roles


class AccionesProgramas:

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
        - Actualizar programa (2)
        - Listar programas (3)
        - Volver (4)
        """)
        accion = input("¿Que quieres hacer?: ")

        if accion == "1":
            self.subirPrograma(usuario)
        elif accion == "2":
            self.actualizarPrograma(usuario)
        elif accion == "3":
            self.listarProgramas()
        elif accion == "4":
            return
        else:
            print("Opción no válida")

    def subirPrograma(self, usuario):
        if not roles.esCalidad(usuario):
            print("\nSolo Aseguramiento de Calidad puede subir programas")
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

    def actualizarPrograma(self, usuario):
        if not roles.esCalidad(usuario):
            print("\nSolo Aseguramiento de Calidad puede actualizar programas")
            return

        print("\nOk!! Vamos a actualizar un programa...")

        idPrograma = input("Digita el código del programa a actualizar: ")

        actual = modeloPrograma.Programa(idPrograma, '', '', '', '').obtener()
        if not actual:
            print("\nNo existe un programa con ese código")
            return

        print("(Presiona Enter para dejar el dato como está)")
        nombrePrograma = input(f"Nombre [{actual[1]}]: ") or actual[1]
        duracion = input(f"Duración en horas [{actual[2]}]: ") or actual[2]
        print("Modalidad: Presencial (1), Virtual (2), A distancia (3)")
        opcion = input(f"Modalidad [{actual[3]}]: ")
        idArea_FK = input(f"Id del centro de formación [{actual[4]}]: ") or actual[4]

        modalidades = {"1": "Presencial", "2": "Virtual", "3": "A distancia"}
        if opcion == "":
            modalidad = actual[3]
        elif opcion in modalidades:
            modalidad = modalidades[opcion]
        else:
            print("\nModalidad no válida")
            return

        programa = modeloPrograma.Programa(idPrograma, nombrePrograma, duracion, modalidad, idArea_FK)
        resultado = programa.actualizar()

        if resultado[0] >= 1:
            print(f"\nPerfecto el programa {resultado[1].nombrePrograma} se actualizó")
        else:
            print("\nNo se actualizó el programa (no hubo cambios o el centro no existe)")

    def eliminarPrograma(self, usuario):
        if not roles.esCalidad(usuario):
            print("\nSolo Aseguramiento de Calidad puede eliminar programas")
            return

        print("\nOk!! Vamos a eliminar un programa...")

        idPrograma = input("Digita el código del programa a eliminar: ")

        programa = modeloPrograma.Programa(idPrograma, '', '', '', '')
        actual = programa.obtener()
        if not actual:
            print("\nNo existe un programa con ese código")
            return

        print(f"\nPrograma: {actual[1]}")
        print(f"Duración: {actual[2]} horas | Modalidad: {actual[3]}")

        # No se elimina un programa que ya tiene información asociada
        dependencias = programa.dependencias()
        if dependencias:
            print("\nNo se puede eliminar el programa porque tiene información asociada:")
            for nombre, cantidad in dependencias:
                print(f"  - {cantidad} {nombre}")
            return

        confirmar = input(f"\n¿Seguro que quieres eliminar el programa {actual[1]}? Esta acción no se puede deshacer (s/n): ")

        if confirmar != "s":
            print("\nSe canceló la eliminación")
            return

        resultado = programa.eliminar()

        if resultado[0] >= 1:
            print(f"\nPerfecto el programa {actual[1]} se eliminó")
        else:
            print("\nNo se eliminó el programa (puede tener información asociada en otras tablas)")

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
        if not roles.esCalidad(usuario):
            print("\nSolo Aseguramiento de Calidad puede agregar registros calificados")
            return

        print("\nOk!! Vamos a agregar un registro calificado...")

        idPrograma_FK = input("Digita el código del programa: ")
        codigo = input("Digita el número del registro calificado: ")
        fechaInicio = self.pedirFecha("Fecha de inicio (AAAA-MM-DD): ")

        registroCal = modeloPrograma.RegistroCalificado(codigo, idPrograma_FK, fechaInicio)
        registro = registroCal.registrar()

        if registro[0] >= 1:
            print("\nPerfecto el registro calificado quedó guardado")
            print(f"Fecha de fin (7 años): {registro[2][0]}")
            print(f"Fecha de renovación: {registro[2][1]}")
            print(f"Primera autoevaluación: {registro[2][2]}")
            print(f"Segunda autoevaluación: {registro[2][3]}")
        else:
            print("\nNo se guardó el registro calificado!!")

    def listarRegistrosCalificados(self):
        registroCal = modeloPrograma.RegistroCalificado('', '', '')
        lista = registroCal.listar()

        if not lista:
            print("\nNo hay registros calificados")
            return

        for fila in lista:
            print(f"\nRegistro {fila[0]} - {fila[1]}")
            print(f"  Inicio: {fila[2]}  Fin: {fila[3]}")
            print(f"  Renovación: {fila[4]}")
            print(f"  1.ª autoevaluación: {fila[5]}  2.ª autoevaluación: {fila[6]}")
