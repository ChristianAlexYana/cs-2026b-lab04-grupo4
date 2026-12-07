def contar_turnos_por_estado(turnos):
    conteo = {}
    for turno in turnos:
        estado = turno.cita.estado.value
        conteo[estado] = conteo.get(estado, 0) + 1
    return conteo