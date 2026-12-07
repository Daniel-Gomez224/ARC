import usuarios.conexion as conexion

connect = conexion.conectar()
database = connect[0]
cursor = connect[1]


class Autoevaluacion:

    def registroDelPrograma(self, idPrograma):
        # Último registro calificado del programa; None si no tiene (o no existe)
        sql = "SELECT idRegistro, codigoRegistro FROM registro_calificado WHERE idPrograma_FK = %s ORDER BY fechaInicio DESC, idRegistro DESC LIMIT 1"

        cursor.execute(sql, (idPrograma,))
        return cursor.fetchone()

    def crear(self, idPrograma, idRegistro, idUsuarioCrea):
        # Devuelve [estado, evidencias, asignaciones]
        # estado: "ok", "existe", "sin_asignaciones" o "error"
        try:
            cursor.execute("SELECT 1 FROM autoevaluacion_programa WHERE idPrograma_FK = %s AND idRegistro_FK = %s", (idPrograma, idRegistro))
            if cursor.fetchone():
                return ["existe", 0, 0]

            cursor.execute("INSERT INTO autoevaluacion_programa (idPrograma_FK, idRegistro_FK, idUsuarioCrea_FK) VALUES (%s, %s, %s)", (idPrograma, idRegistro, idUsuarioCrea))
            idAuto = cursor.lastrowid

            # Cada evidencia del programa se asigna a los usuarios activos de los roles
            # que la evalúan (tabla evidencia_rol) y que son del mismo centro
            sql = """INSERT INTO calificacion_evidencia (idAutoevaluacionPrograma_FK, idEvidencia_FK, idUsuario_FK)
                     SELECT %s, e.idEvidencia, u.idUsuario
                     FROM evidencias e
                     INNER JOIN programas_formacion pp ON pp.idPrograma = e.idPrograma_FK
                     INNER JOIN evidencia_rol er ON er.idEvidencia_FK = e.idEvidencia
                     INNER JOIN usuarios u ON u.idrol_FK = er.idRol_FK AND u.estado = 'activo'
                     INNER JOIN programas_formacion pu ON pu.idPrograma = u.idPrograma_FK
                     WHERE e.idPrograma_FK = %s AND pu.idArea_FK = COALESCE(e.idCentro_FK, pp.idArea_FK)"""
            cursor.execute(sql, (idAuto, idPrograma))
            asignaciones = cursor.rowcount

            cursor.execute("SELECT COUNT(DISTINCT idEvidencia_FK) FROM calificacion_evidencia WHERE idAutoevaluacionPrograma_FK = %s", (idAuto,))
            evidencias = cursor.fetchone()[0]

            if asignaciones == 0:
                database.rollback()
                return ["sin_asignaciones", 0, 0]

            database.commit()
            return ["ok", evidencias, asignaciones]
        except Exception as e:
            print(e)
            database.rollback()
            return ["error", 0, 0]

    def resumenAsignado(self, idUsuario):
        sql = """SELECT co.idCondicion, co.nombre, COUNT(*), SUM(c.nota IS NOT NULL)
                 FROM calificacion_evidencia c
                 INNER JOIN evidencias e ON e.idEvidencia = c.idEvidencia_FK
                 INNER JOIN condiciones co ON co.idCondicion = e.idCondicion_FK
                 WHERE c.idUsuario_FK = %s
                 GROUP BY co.idCondicion, co.nombre
                 ORDER BY co.idCondicion"""

        cursor.execute(sql, (idUsuario,))
        return cursor.fetchall()

    def evidenciasAsignadas(self, idUsuario, idCondicion, soloPendientes):
        sql = """SELECT c.idCalificacion, e.idEvidencia, e.nombre_archivo, p.nombrePrograma, c.nota
                 FROM calificacion_evidencia c
                 INNER JOIN autoevaluacion_programa a ON a.idAutoevaluacionPrograma = c.idAutoevaluacionPrograma_FK
                 INNER JOIN programas_formacion p ON p.idPrograma = a.idPrograma_FK
                 INNER JOIN evidencias e ON e.idEvidencia = c.idEvidencia_FK
                 WHERE c.idUsuario_FK = %s AND e.idCondicion_FK = %s"""
        if soloPendientes:
            sql += " AND c.nota IS NULL"
        sql += " ORDER BY e.idEvidencia"

        cursor.execute(sql, (idUsuario, idCondicion))
        return cursor.fetchall()

    def calificar(self, idCalificacion, idUsuario, nota):
        # Solo el usuario al que se le asignó la evidencia puede calificarla
        sql = "UPDATE calificacion_evidencia SET nota = %s, fechaCalificacion = NOW() WHERE idCalificacion = %s AND idUsuario_FK = %s"
        try:
            cursor.execute(sql, (nota, idCalificacion, idUsuario))
            database.commit()
            return cursor.rowcount
        except Exception as e:
            print(e)
            return 0

    def centroDelUsuario(self, idUsuario):
        sql = "SELECT p.idArea_FK FROM usuarios u INNER JOIN programas_formacion p ON p.idPrograma = u.idPrograma_FK WHERE u.idUsuario = %s"

        cursor.execute(sql, (idUsuario,))
        fila = cursor.fetchone()
        return fila[0] if fila else None

    def resultados(self, idCentro):
        # Nota por condición = promedio de las notas de cada evidencia (promedio de sus evaluadores).
        # idCentro None = todos los centros (Dirección General)
        sql = """SELECT x.idAuto, x.idPrograma, x.nombrePrograma, x.codigoRegistro, x.idCondicion, x.nombre,
                        ROUND(AVG(x.notaEvidencia), 1), SUM(x.notaEvidencia IS NOT NULL), COUNT(*)
                 FROM (
                     SELECT a.idAutoevaluacionPrograma AS idAuto, p.idPrograma, p.nombrePrograma, r.codigoRegistro,
                            co.idCondicion, co.nombre, c.idEvidencia_FK, AVG(c.nota) AS notaEvidencia
                     FROM calificacion_evidencia c
                     INNER JOIN autoevaluacion_programa a ON a.idAutoevaluacionPrograma = c.idAutoevaluacionPrograma_FK
                     INNER JOIN registro_calificado r ON r.idRegistro = a.idRegistro_FK
                     INNER JOIN programas_formacion p ON p.idPrograma = a.idPrograma_FK
                     INNER JOIN evidencias e ON e.idEvidencia = c.idEvidencia_FK
                     INNER JOIN condiciones co ON co.idCondicion = e.idCondicion_FK
                     WHERE (%s IS NULL OR p.idArea_FK = %s)
                     GROUP BY a.idAutoevaluacionPrograma, p.idPrograma, p.nombrePrograma, r.codigoRegistro, co.idCondicion, co.nombre, c.idEvidencia_FK
                 ) x
                 GROUP BY x.idAuto, x.idPrograma, x.nombrePrograma, x.codigoRegistro, x.idCondicion, x.nombre
                 ORDER BY x.idAuto, x.idCondicion"""

        cursor.execute(sql, (idCentro, idCentro))
        return cursor.fetchall()

    def rolesPorEvidencia(self, idCondicion):
        sql = """SELECT e.idEvidencia, e.nombre_archivo, GROUP_CONCAT(r.nombrerol ORDER BY r.idRol SEPARATOR ', ')
                 FROM evidencias e
                 LEFT JOIN evidencia_rol er ON er.idEvidencia_FK = e.idEvidencia
                 LEFT JOIN roles r ON r.idRol = er.idRol_FK
                 WHERE e.idCondicion_FK = %s
                 GROUP BY e.idEvidencia, e.nombre_archivo
                 ORDER BY e.idEvidencia"""

        cursor.execute(sql, (idCondicion,))
        return cursor.fetchall()

    def asignarRol(self, idEvidencia, idRol):
        try:
            cursor.execute("INSERT IGNORE INTO evidencia_rol (idEvidencia_FK, idRol_FK) VALUES (%s, %s)", (idEvidencia, idRol))
            database.commit()
            return cursor.rowcount
        except Exception as e:
            print(e)
            return 0

    def quitarRol(self, idEvidencia, idRol):
        try:
            cursor.execute("DELETE FROM evidencia_rol WHERE idEvidencia_FK = %s AND idRol_FK = %s", (idEvidencia, idRol))
            database.commit()
            return cursor.rowcount
        except Exception as e:
            print(e)
            return 0

    def listarRoles(self):
        cursor.execute("SELECT idRol, nombrerol FROM roles ORDER BY idRol")
        return cursor.fetchall()
