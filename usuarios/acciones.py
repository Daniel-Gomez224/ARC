import usuarios.usuario as modelo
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
        - Actualizar perfil (4)
        - Crear usuario de calidad (5)
        - Salir (6)
        """)
        accion = input("¿Que quieres hacer?: ")

        if accion == "1":
            print("Esta opción todavía no está programada")
            self.proximasAcciones(usuario)
        elif accion == "2":
            print("Esta opción todavía no está programada")
            self.proximasAcciones(usuario)
        elif accion == "3":
            print("Esta opción todavía no está programada")
            self.proximasAcciones(usuario)
        elif accion == "6":
            print(f"ok {self.texto(usuario[1])}, hasta pronto!!")
            exit()
        elif accion == "5":
            self.actualizarPerfil()
            self.proximasAcciones(usuario)
        elif accion == "4":
            self.crearUsuarioCalidad(usuario)
            self.proximasAcciones(usuario)
        else:
            print("Opción no válida")
            self.proximasAcciones(usuario)