from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import autoevaluaciones.autoevaluacion as modelo
import usuarios.roles as roles


class AccionesAutoevaluacion:

    def coma(self, valor):
        # Muestra los decimales con coma: 4.5 -> 4,5
        return "-" if valor is None else str(valor).replace(".", ",")

    def leerNota(self, texto):
        # Nota de 0 a 5 con máximo un decimal (acepta 4,5 o 4.5); None si no es válida
        try:
            nota = Decimal(texto.replace(",", ".").strip())
            if nota < 0 or nota > 5 or nota != nota.quantize(Decimal("0.1")):
                return None
            return nota
        except InvalidOperation:
            return None

    def menu(self, usuario):
        print("""
        Autoevaluación:
        - Crear autoevaluación (1)
        - Mis evidencias asignadas / calificar (2)
        - Resultados (3)
        - Ver qué roles evalúan cada evidencia (4)
        - Asignar o quitar un rol de una evidencia (5)
        - Volver (6)
        """)
        accion = input("¿Que quieres hacer?: ")

        autoevaluacion = modelo.Autoevaluacion()

        if accion == "1":
            self.crearAutoevaluacion(usuario, autoevaluacion)
        elif accion == "2":
            self.misEvidencias(usuario, autoevaluacion)
        elif accion == "3":
            self.resultados(usuario, autoevaluacion)
        elif accion == "4":
            self.verRoles(autoevaluacion)
        elif accion == "5":
            self.cambiarRol(usuario, autoevaluacion)
        elif accion == "6":
            return
        else:
            print("Opción no válida")

    def crearAutoevaluacion(self, usuario, autoevaluacion):
        if not roles.esRegional(usuario):
            print("\nSolo Aseguramiento de Calidad Regional puede crear autoevaluaciones")
            return

        print("\nOk!! Vamos a crear una autoevaluación...")

        idPrograma = input("Digita el código del programa: ")
        registro = autoevaluacion.registroDelPrograma(idPrograma)

        if not registro:
            print("\nEl programa no existe o no tiene registro calificado. Agrégalo primero en Registro calificado")
            return

        resultado = autoevaluacion.crear(idPrograma, registro[0], usuario[0])

        if resultado[0] == "ok":
            print(f"\nPerfecto, la autoevaluación quedó creada con el registro calificado {registro[1]}")
            print(f"Evidencias por evaluar: {resultado[1]}")
            print(f"Asignaciones a evaluadores: {resultado[2]}")
        elif resultado[0] == "existe":
            print(f"\nYa existe una autoevaluación de este programa para el registro calificado {registro[1]}")
        elif resultado[0] == "sin_asignaciones":
            print("\nNo se creó: el programa no tiene evidencias o no hay usuarios activos de los roles que las evalúan en su centro")
        else:
            print("\nNo se creó la autoevaluación!!")

    def misEvidencias(self, usuario, autoevaluacion):
        resumen = autoevaluacion.resumenAsignado(usuario[0])

        if not resumen:
            print("\nNo tienes evidencias asignadas")
            return

        print("\nCondición | Asignadas | Calificadas")
        for fila in resumen:
            print(f"{fila[0]} - {fila[1]} | {fila[2]} | {fila[3]}")

        condicion = input("\nDigita el número de la condición para calificar (Enter para volver): ")
        if condicion == "":
            return
        if not condicion.isdigit():
            print("\nCondición no válida")
            return

        pendientes = input("¿Solo las pendientes? (s/n): ").lower() != "n"
        lista = autoevaluacion.evidenciasAsignadas(usuario[0], condicion, pendientes)

        if not lista:
            print("\nNo hay evidencias para mostrar en esa condición")
            return

        print("\nNota de 0 a 5 con un decimal (ejemplo 4,5). Enter para saltar, s para salir.")
        for fila in lista:
            print(f"\nEvidencia {fila[1]}: {fila[2]} ({fila[3]})")
            print(f"Nota actual: {self.coma(fila[4])}")
            texto = input("Nota: ")

            if texto == "":
                continue
            if texto.lower() == "s":
                break

            nota = self.leerNota(texto)
            if nota is None:
                print("Nota no válida, se deja como estaba")
                continue

            if autoevaluacion.calificar(fila[0], usuario[0], nota) >= 1:
                print(f"Nota {self.coma(nota)} guardada")
            else:
                print("No se guardó la nota (la nota es la misma o hubo un error)")

    def resultados(self, usuario, autoevaluacion):
        if roles.esDireccion(usuario):
            idCentro = None
        elif roles.esAdminCentro(usuario) or roles.esRegional(usuario):
            idCentro = autoevaluacion.centroDelUsuario(usuario[0])
            if idCentro is None:
                print("\nNo se pudo determinar tu centro de formación")
                return
        else:
            print("\nNo tienes permiso para ver los resultados")
            return

        filas = autoevaluacion.resultados(idCentro)

        if not filas:
            print("\nNo hay autoevaluaciones para mostrar")
            return

        actual = None
        notas = []
        for fila in filas + [None]:
            if actual is not None and (fila is None or fila[0] != actual):
                self.imprimirTotal(notas)
                notas = []
            if fila is None:
                break
            if fila[0] != actual:
                actual = fila[0]
                print(f"\nPrograma {fila[1]} - {fila[2]} (registro calificado {fila[3]})")
            print(f"  Condición {fila[4]} - {fila[5]}: {self.coma(fila[6])}  ({fila[7]} de {fila[8]} evidencias con nota)")
            if fila[6] is not None:
                notas.append(Decimal(fila[6]))

    def imprimirTotal(self, notas):
        if not notas:
            print("  Nota total: sin calificaciones todavía")
            return
        total = (sum(notas) / len(notas)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        print(f"  Nota total del programa: {self.coma(total)}")

    def verRoles(self, autoevaluacion):
        condicion = input("\nDigita el número de la condición: ")
        if not condicion.isdigit():
            print("\nCondición no válida")
            return

        lista = autoevaluacion.rolesPorEvidencia(condicion)
        if not lista:
            print("\nNo hay evidencias en esa condición")
            return

        for fila in lista:
            print(f"Evidencia {fila[0]}: {fila[1]} -> {fila[2] or 'sin roles asignados'}")

    def cambiarRol(self, usuario, autoevaluacion):
        if not roles.esCalidad(usuario):
            print("\nSolo Aseguramiento de Calidad puede cambiar los roles de las evidencias")
            return

        print("\nRoles disponibles:")
        for fila in autoevaluacion.listarRoles():
            print(f"{fila[0]} - {fila[1]}")

        idEvidencia = input("\nDigita el número de la evidencia: ")
        idRol = input("Digita el id del rol: ")
        if not (idEvidencia.isdigit() and idRol.isdigit()):
            print("\nDatos no válidos")
            return

        accion = input("¿Asignar (a) o quitar (q) el rol?: ").lower()
        if accion == "a":
            cambio = autoevaluacion.asignarRol(idEvidencia, idRol)
        elif accion == "q":
            cambio = autoevaluacion.quitarRol(idEvidencia, idRol)
        else:
            print("\nOpción no válida")
            return

        if cambio >= 1:
            print("\nListo. El cambio vale para las autoevaluaciones que se creen desde ahora")
        else:
            print("\nNo hubo cambios (la evidencia o el rol no existen, o ya estaba así)")
