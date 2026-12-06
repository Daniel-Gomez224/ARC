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