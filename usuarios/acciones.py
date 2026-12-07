import usuarios.usuario as modelo
import usuarios.roles as roles
from programas import acciones as accionesProgramas
from autoevaluaciones import acciones as accionesAutoevaluacion
import datetime


class Acciones:

    def registro(self):
        print("\nOk!! Vamos a registrarte en el sistema...")
        
        nombre = input("¿Cual es tu nombre?: ")
        apellidoUsuario = input("¿Cuales son tus apellidos?: ")
        numero_identificacion = input("Digita tu numero de identificacion: ")
        correo = input("Digita tu email: ")
        contrasena = input("Digita tu contraseña: ")
         
        fecha_registro = datetime.datetime.now()
        idPrograma_FK = input("Digita tu id de programa: ")
        idrol_FK = input("Digita tu id de rol: ")
        
        usuario = modelo.Usuario(nombre, apellidoUsuario, numero_identificacion, correo, contrasena, fecha_registro, idPrograma_FK, idrol_FK)
        registro = usuario.registrar()

        if registro[0] >= 1:
            print(f"\nPerfecto {registro[1].nombre} te has registrado con el email {registro[1].correo}")
        else:
            print("\nNo te has registrado correctamente!!")

    def login(self):
        print("\nVale!! Identificate en el sistema...")

        try:
            correo = input("Digita tu email: ")
            password = input("Digita tu contraseña: ")
    
            usuario = modelo.Usuario('', '', '', correo, password, '', '', '')
            login = usuario.identificar()
    
            if login:
                self.correo = correo
                print(f"\nBienvenido {self.texto(login[1])}, ha ingresado correctamente en el sistema")
                self.proximasAcciones(login)
            else:
                print("Correo o contraseña incorrectos")
        except Exception as e:
            print(f"Login incorrecto!! {type(e).__name__}: {e}")

    def texto(self, valor):
        # Las columnas varbinary llegan como bytes
        if isinstance(valor, (bytes, bytearray)):
            return valor.decode('utf8').rstrip('\x00')
        return valor

    def proximasAcciones(self, usuario):
        print("""
        Acciones disponibles:
        - Registro Calificado (1)
        - Programas Formacion (2)
        - Eliminar programa (3)
        - Salir (4)
        - Actualizar perfil (5)
        - Crear usuario de calidad (6)
        - Autoevaluación (7)
        """)
        accion = input("¿Que quieres hacer?: ")

        if accion == "1":
            programas = accionesProgramas.AccionesProgramas()
            programas.registroCalificado(usuario)
            self.proximasAcciones(usuario)
        elif accion == "2":
            programas = accionesProgramas.AccionesProgramas()
            programas.programasFormacion(usuario)
            self.proximasAcciones(usuario)
        elif accion == "3":
            programas = accionesProgramas.AccionesProgramas()
            programas.eliminarPrograma(usuario)
            self.proximasAcciones(usuario)
        elif accion == "4":
            print(f"ok {self.texto(usuario[1])}, hasta pronto!!")
            exit()
        elif accion == "5":
            self.actualizarPerfil()
            self.proximasAcciones(usuario)
        elif accion == "6":
            self.crearUsuarioCalidad(usuario)
            self.proximasAcciones(usuario)
        elif accion == "7":
            autoevaluacion = accionesAutoevaluacion.AccionesAutoevaluacion()
            autoevaluacion.menu(usuario)
            self.proximasAcciones(usuario)
        else:
            print("Opción no válida")
            self.proximasAcciones(usuario)

    def actualizarPerfil(self):
        print("\nVale!! Vamos a actualizar tu perfil...")

        nombre = input("¿Cual es tu nombre?: ")
        apellidoUsuario = input("¿Cuales son tus apellidos?: ")
        correo = input("Digita tu email: ")

        usuario = modelo.Usuario(nombre, apellidoUsuario, '', correo, '', '', '', '')
        actualizado = usuario.actualizar(self.correo)

        if actualizado[0] >= 1:
            self.correo = correo
            print(f"\nPerfecto {actualizado[1].nombre} tu perfil se actualizó")
        else:
            print("\nNo se pudo actualizar el perfil!!")

        cambiar = input("¿Quieres cambiar tu contraseña? (s/n): ")

        if cambiar == "s":
            contrasena = input("Digita tu nueva contraseña: ")

            usuario = modelo.Usuario('', '', '', self.correo, contrasena, '', '', '')
            cambio = usuario.cambiarContrasena(self.correo)

            if cambio[0] >= 1:
                print("\nTu contraseña se actualizó")
            else:
                print("\nNo se pudo cambiar la contraseña!!")

    def crearUsuarioCalidad(self, usuario):
        # El rol viene en la última columna de la fila del login
        if not roles.esCalidad(usuario):
            print("\nNo tienes permiso para crear usuarios de calidad")
            return

        print("\nOk!! Vamos a crear un usuario de calidad...")

        # Dirección General puede crear de los dos tipos; Regional solo Regional
        if roles.esDireccion(usuario):
            print("Tipo de usuario: Dirección General (1), Regional (2)")
            tipo = input("Digita el tipo: ")
            if tipo == "1":
                rol_nuevo = roles.ROL_DIRECCION
            elif tipo == "2":
                rol_nuevo = roles.ROL_REGIONAL
            else:
                print("\nTipo no válido")
                return
        else:
            rol_nuevo = roles.ROL_REGIONAL

        nombre = input("¿Cual es el nombre?: ")
        apellidoUsuario = input("¿Cuales son los apellidos?: ")
        numero_identificacion = input("Digita el numero de identificacion: ")
        correo = input("Digita el email: ")
        contrasena = input("Digita una contraseña temporal: ")

        fecha_registro = datetime.datetime.now()
        idPrograma_FK = input("Digita el id de programa: ")
        idrol_FK = rol_nuevo

        nuevo = modelo.Usuario(nombre, apellidoUsuario, numero_identificacion, correo, contrasena, fecha_registro, idPrograma_FK, idrol_FK)
        registro = nuevo.registrar()

        if registro[0] >= 1:
            print(f"\nPerfecto {registro[1].nombre} quedó creado con el email {registro[1].correo}")
        else:
            print("\nNo se creó el usuario correctamente!!")
