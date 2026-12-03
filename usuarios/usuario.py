import base64
import datetime
import hashlib
import usuarios.conexion as conexion

connect = conexion.conectar()
database = connect[0]
cursor = connect[1]

class Usuario:

    def __init__(self, nombre, apellidos, numero, email, password, datetime, idPrograma_FK, idrol_FK):
        self.nombre = nombre
        self.apellidoUsuario = apellidos
        self.numero_identificacion = numero
        self.correo = email
        self.contrasena = password
        self.fecha_registro = datetime
        self.idPrograma_FK = idPrograma_FK
        self.idrol_FK = idrol_FK

    def registrar(self):
        fecha = datetime.datetime.now()

        # Cifrar contraseña
        cifrado = hashlib.sha256()
        cifrado.update(self.contrasena.encode('utf8'))

        sql = "INSERT INTO usuarios (nombre, apellidoUsuario, numero_identificacion, correo, contrasena, fecha_registro, idPrograma_FK, idrol_FK) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
        usuario = (self.nombre, self.apellidoUsuario, self.numero_identificacion, self.correo, base64.b64encode(cifrado.digest()).decode('ascii'), self.fecha_registro, self.idPrograma_FK, self.idrol_FK)
        try:
            cursor.execute(sql, usuario)
            database.commit()
            result = [cursor.rowcount, self]
        except Exception as e:
            print(e)
            result = [0, self]

        return result

    def identificar(self):
        sql = "SELECT * FROM usuarios WHERE correo = %s AND contrasena = %s"

        cifrado = hashlib.sha256()
        cifrado.update(self.contrasena.encode('utf8'))

        usuario = (self.correo, base64.b64encode(cifrado.digest()).decode('ascii'))

        cursor.execute(sql, usuario)
        result = cursor.fetchone()

        return result