# Ids de la tabla roles que usa el sistema para los permisos
ROL_REGIONAL = 6      # Aseguramiento de Calidad Regional (agrega registros calificados)
ROL_DIRECCION = 20    # Aseguramiento de Calidad Dirección General (administra programas de formación)

NOMBRES = {
    ROL_REGIONAL: "Aseguramiento de Calidad Regional",
    ROL_DIRECCION: "Aseguramiento de Calidad Dirección General",
}


def esCalidad(usuario):
    # El rol viene en la última columna de la fila del login
    return usuario[-1] in (ROL_REGIONAL, ROL_DIRECCION)


def esDireccion(usuario):
    return usuario[-1] == ROL_DIRECCION


def esRegional(usuario):
    return usuario[-1] == ROL_REGIONAL
