"""Consultas y reglas de eventos e inscripciones."""

from datetime import datetime, time, timedelta, timezone

from backend.nucleo.utilidades import procesar_evento
from backend.nucleo.validacion import supera_largo

CATEGORIAS = ('academico', 'cultural', 'deportivo', 'bienestar')

# Largo máximo de los textos de un evento (Issue #110). Igual que el maxlength al editarlo.
MAX_TITULO = 120
MAX_DESCRIPCION = 1000
MAX_ORGANIZADOR = 100
MAX_LUGAR = 120

EVENTO_NO_ENCONTRADO = 'No encontramos ese evento. Puede que lo hayan eliminado.'

# Colombia no usa horario de verano: siempre es UTC-5. Se usa un desfase fijo para
# no depender de la base de datos de zonas horarias del sistema (Docker, Windows).
ZONA_COLOMBIA = timezone(timedelta(hours=-5), 'America/Bogota')


def _ahora_utc():
    return datetime.now(timezone.utc)


def hoy_colombia():
    """Fecha de hoy en Colombia, sin importar la zona horaria del servidor."""
    return _ahora_utc().astimezone(ZONA_COLOMBIA).date()


def validar_textos(titulo, descripcion, lugar, organizador):
    """Lanza ValueError con el mensaje para el usuario si un texto pasa de su largo máximo."""
    for nombre, texto, maximo in (('El título', titulo, MAX_TITULO),
                                  ('La descripción', descripcion, MAX_DESCRIPCION),
                                  ('El lugar', lugar, MAX_LUGAR),
                                  ('El organizador', organizador, MAX_ORGANIZADOR)):
        if supera_largo(texto, maximo):
            raise ValueError(f'{nombre} no puede superar {maximo} caracteres.')


def validar(fecha, hora_inicio, hora_fin, cupos, inscritos=0, hoy=None, fecha_actual=None):
    """Revisa la fecha, las horas y los cupos de un evento (Issue #101, RF-27, RF-28).

    Devuelve (fecha, hora_inicio, hora_fin, cupos) ya limpios, con None donde el
    campo vino vacío, o lanza ValueError con el mensaje que ve el usuario.

    - fecha: AAAA-MM-DD y no anterior a hoy (la fecha de Colombia, UTC-5). Al editar, si no se cambió
      (fecha_actual), se acepta aunque ya haya pasado, para poder corregir otros datos.
    - hora_inicio y hora_fin: HH:MM; si están las dos, la de fin va después.
    - cupos: vacío significa sin límite; si hay un valor, entero mayor que cero y
      no menor que los inscritos.
    """
    fecha = (fecha or '').strip()
    hora_inicio = (hora_inicio or '').strip() or None
    hora_fin = (hora_fin or '').strip() or None
    cupos = str(cupos if cupos is not None else '').strip()

    try:
        dia = datetime.strptime(fecha, '%Y-%m-%d').date()
    except ValueError:
        raise ValueError('La fecha del evento no es válida.') from None
    if fecha != fecha_actual and dia < (hoy or hoy_colombia()):
        raise ValueError('La fecha del evento no puede ser anterior a hoy.')

    inicio = _leer_hora(hora_inicio)
    fin = _leer_hora(hora_fin)
    if inicio and fin and fin <= inicio:
        raise ValueError('La hora de fin debe ser posterior a la de inicio.')

    if not cupos:
        return fecha, hora_inicio, hora_fin, None
    if not (cupos.isascii() and cupos.isdigit()) or int(cupos) < 1:
        raise ValueError('Los cupos deben ser un número entero mayor que cero.')
    cupos = int(cupos)
    if cupos < inscritos:
        raise ValueError(f'Los cupos no pueden ser menores que los {inscritos} inscritos.')
    return fecha, hora_inicio, hora_fin, cupos


def _leer_hora(texto):
    if texto is None:
        return None
    try:
        return time.fromisoformat(texto)
    except ValueError:
        raise ValueError('La hora del evento no es válida.') from None


def listar_proximos(conn, usuario_id, categoria):
    """Devuelve los eventos futuros, opcionalmente de una categoría."""
    where = ""
    parametros = [usuario_id]
    if categoria in CATEGORIAS:
        where = "AND e.categoria = ?"
        parametros.append(categoria)

    filas = conn.execute(f"""
        SELECT e.*,
               (SELECT 1 FROM inscripciones_evento i
                WHERE i.evento_id = e.id AND i.usuario_id = ?) AS inscrito,
               CASE WHEN e.cupos IS NULL THEN NULL
                    ELSE e.cupos - (SELECT COUNT(*) FROM inscripciones_evento i2 WHERE i2.evento_id = e.id)
               END AS cupos_libres
        FROM eventos e
        WHERE e.fecha >= date('now') {where}
        ORDER BY e.fecha ASC, e.hora_inicio ASC
    """, parametros).fetchall()
    return [procesar_evento(fila) for fila in filas]


def crear(conn, creador_id, titulo, descripcion, categoria, fecha, hora_inicio, hora_fin, lugar, cupos, organizador):
    conn.execute("""
        INSERT INTO eventos (creador_id, titulo, descripcion, categoria, fecha, hora_inicio, hora_fin, lugar, cupos, organizador)
        VALUES (?,?,?,?,?,?,?,?,?,?)
    """, (creador_id, titulo, descripcion, categoria, fecha, hora_inicio, hora_fin, lugar, cupos, organizador))
    conn.commit()


def obtener_cupos(conn, evento_id):
    return conn.execute("SELECT cupos FROM eventos WHERE id = ?", (evento_id,)).fetchone()


def contar_inscritos(conn, evento_id):
    return conn.execute(
        "SELECT COUNT(*) AS n FROM inscripciones_evento WHERE evento_id = ?", (evento_id,)
    ).fetchone()['n']


def alternar_inscripcion(conn, evento_id, usuario_id, cupos):
    """Inscribe o cancela al usuario. Devuelve si quedó inscrito, o None si no hay cupos."""
    inscrito = conn.execute(
        "SELECT 1 FROM inscripciones_evento WHERE evento_id = ? AND usuario_id = ?",
        (evento_id, usuario_id),
    ).fetchone()
    if inscrito:
        conn.execute(
            "DELETE FROM inscripciones_evento WHERE evento_id = ? AND usuario_id = ?",
            (evento_id, usuario_id),
        )
        resultado = False
    else:
        if cupos is not None and contar_inscritos(conn, evento_id) >= cupos:
            return None
        conn.execute(
            "INSERT INTO inscripciones_evento (evento_id, usuario_id) VALUES (?,?)",
            (evento_id, usuario_id),
        )
        resultado = True
    conn.commit()
    return resultado


def calcular_cupos_libres(conn, evento_id, cupos):
    if cupos is None:
        return None
    return cupos - contar_inscritos(conn, evento_id)


def obtener_detalle(conn, evento_id, usuario_id):
    """Devuelve un evento procesado con la inscripción del usuario, o None."""
    fila = conn.execute("""
        SELECT e.*,
               (SELECT 1 FROM inscripciones_evento i
                WHERE i.evento_id = e.id AND i.usuario_id = ?) AS inscrito,
               CASE WHEN e.cupos IS NULL THEN NULL
                    ELSE e.cupos - (SELECT COUNT(*) FROM inscripciones_evento i2
                                   WHERE i2.evento_id = e.id)
               END AS cupos_libres
        FROM eventos e WHERE e.id = ?
    """, (usuario_id, evento_id)).fetchone()
    return procesar_evento(fila) if fila else None


def listar_participantes_resumen(conn, evento_id):
    return conn.execute("""
        SELECT u.id, u.nombre, u.avatar_url
        FROM inscripciones_evento ie
        JOIN usuarios u ON u.id = ie.usuario_id
        WHERE ie.evento_id = ?
        ORDER BY ie.creado_en ASC
    """, (evento_id,)).fetchall()


def listar_participantes(conn, evento_id):
    return conn.execute("""
        SELECT u.id, u.nombre, u.avatar_url, u.carrera, u.universidad,
               ie.creado_en
        FROM inscripciones_evento ie
        JOIN usuarios u ON u.id = ie.usuario_id
        WHERE ie.evento_id = ?
        ORDER BY ie.creado_en ASC
    """, (evento_id,)).fetchall()


def obtener(conn, evento_id):
    return conn.execute("SELECT * FROM eventos WHERE id = ?", (evento_id,)).fetchone()


def actualizar(conn, evento_id, titulo, descripcion, categoria, fecha, hora_inicio, hora_fin, lugar, organizador, cupos):
    conn.execute("""
        UPDATE eventos
        SET titulo=?, descripcion=?, categoria=?, fecha=?,
            hora_inicio=?, hora_fin=?, lugar=?, organizador=?, cupos=?
        WHERE id=?
    """, (titulo, descripcion, categoria, fecha, hora_inicio, hora_fin, lugar, organizador, cupos, evento_id))
    conn.commit()


def eliminar(conn, evento_id):
    """Elimina el evento y sus inscripciones."""
    conn.execute("DELETE FROM inscripciones_evento WHERE evento_id = ?", (evento_id,))
    conn.execute("DELETE FROM eventos WHERE id = ?", (evento_id,))
    conn.commit()
