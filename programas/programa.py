import calendar
import datetime
import usuarios.conexion as conexion

connect = conexion.conectar()
database = connect[0]
cursor = connect[1]

class Programa:

    def __init__(self, idPrograma, nombrePrograma, duracion, modalidad, idArea_FK):
        self.idPrograma = idPrograma
        self.nombrePrograma = nombrePrograma
        self.duracion = duracion
        self.modalidad = modalidad
        self.idArea_FK = idArea_FK

    def registrar(self):
        fecha = datetime.date.today()

        sql = "INSERT INTO programas_formacion (idPrograma, nombrePrograma, duracion, modalidad, fechaRegistro, idArea_FK) VALUES (%s, %s, %s, %s, %s, %s)"
        programa = (self.idPrograma, self.nombrePrograma, self.duracion, self.modalidad, fecha, self.idArea_FK)
        try:
            cursor.execute(sql, programa)
            database.commit()
            result = [cursor.rowcount, self]
        except Exception as e:
            print(e)
            result = [0, self]

        return result

    def listar(self, buscar):
        sql = "SELECT idPrograma, nombrePrograma, modalidad FROM programas_formacion WHERE nombrePrograma LIKE %s ORDER BY nombrePrograma"

        cursor.execute(sql, ("%" + buscar + "%",))
        result = cursor.fetchall()

        return result

    def obtener(self):
        
        sql = "SELECT idPrograma, nombrePrograma, duracion, modalidad, idArea_FK FROM programas_formacion WHERE idPrograma = %s"

        cursor.execute(sql, (self.idPrograma,))
        result = cursor.fetchone()

        return result

    def actualizar(self):
        sql = "UPDATE programas_formacion SET nombrePrograma = %s, duracion = %s, modalidad = %s, idArea_FK = %s WHERE idPrograma = %s"
        programa = (self.nombrePrograma, self.duracion, self.modalidad, self.idArea_FK, self.idPrograma)
        try:
            cursor.execute(sql, programa)
            database.commit()
            result = [cursor.rowcount, self]
        except Exception as e:
            print(e)
            result = [0, self]

        return result


class RegistroCalificado:

    def __init__(self, codigo, idPrograma_FK, fechaInicio):
        self.codigo = codigo
        self.idPrograma_FK = idPrograma_FK
        self.fechaInicio = fechaInicio

    def sumarMeses(self, fecha, meses):
        mes = fecha.month - 1 + meses
        anio = fecha.year + mes // 12
        mes = mes % 12 + 1
        dia = min(fecha.day, calendar.monthrange(anio, mes)[1])
        return datetime.date(anio, mes, dia)

    def calcularFechas(self):
        # La fecha fin no se digita: se calcula (fecha inicio + 7 años)
        fin = self.sumarMeses(self.fechaInicio, 84)
        renovacion = fin - datetime.timedelta(days=367)    # fecha fin - 367 días
        primera = self.sumarMeses(self.fechaInicio, 30)   # fecha inicio + 2,5 años
        segunda = self.sumarMeses(self.fechaInicio, 60)   # fecha inicio + 5 años
        return [fin, renovacion, primera, segunda]

    def registrar(self):
        fechas = self.calcularFechas()

        sql = "INSERT INTO registro_calificado (codigoRegistro, idPrograma_FK, fechaInicio, fechaFin, fechaRenovacion, fechaPrimeraAutoevaluacion, fechaSegundaAutoevaluacion) VALUES (%s, %s, %s, %s, %s, %s, %s)"
        registro = (self.codigo, self.idPrograma_FK, self.fechaInicio, fechas[0], fechas[1], fechas[2], fechas[3])
        try:
            cursor.execute(sql, registro)
            database.commit()
            result = [cursor.rowcount, self, fechas]
        except Exception as e:
            print(e)
            result = [0, self, fechas]

        return result

    def listar(self):
        sql = "SELECT r.codigoRegistro, p.nombrePrograma, r.fechaInicio, r.fechaFin, r.fechaRenovacion, r.fechaPrimeraAutoevaluacion, r.fechaSegundaAutoevaluacion FROM registro_calificado r INNER JOIN programas_formacion p ON p.idPrograma = r.idPrograma_FK ORDER BY r.fechaRenovacion"

        cursor.execute(sql)
        result = cursor.fetchall()

        return result
