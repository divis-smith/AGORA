"""Transformaciones de datos compartidas por las rutas."""

import json
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit


_MESES_ES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun',
             'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']


# Colombia no usa horario de verano: siempre es UTC-5. Se usa un desfase fijo para
# no depender de la base de datos de zonas horarias del sistema (Docker, Windows).
ZONA_COLOMBIA = timezone(timedelta(hours=-5), 'America/Bogota')


def _leer_utc(fecha_str):
    """Lee una fecha guardada por SQLite, que siempre está en UTC. None si no se entiende."""
    try:
        return datetime.strptime(str(fecha_str), '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def fecha_colombia(fecha_str):
    """'2026-12-14 01:00:00' (UTC) -> '2026-12-13', el día que es en Colombia (Issue #316)."""
    fecha = _leer_utc(fecha_str)
    return fecha.astimezone(ZONA_COLOMBIA).strftime('%Y-%m-%d') if fecha else ''


def hora_colombia(fecha_str):
    """'2026-12-13 20:41:00' (UTC) -> '15:41', la hora de Colombia (Issue #316)."""
    fecha = _leer_utc(fecha_str)
    return fecha.astimezone(ZONA_COLOMBIA).strftime('%H:%M') if fecha else ''


def tiempo_relativo(fecha_str):
    """Convierte una fecha de la base (UTC) a texto relativo legible."""
    fecha = _leer_utc(fecha_str)
    if fecha is None:
        return ''
    delta = datetime.now(timezone.utc) - fecha
    segundos = int(delta.total_seconds())
    if segundos < 60:
        return 'ahora mismo'
    if segundos < 3600:
        return f'hace {segundos // 60}min'
    if segundos < 86400:
        return f'hace {segundos // 3600}h'
    return f'hace {delta.days} días'


def parsear_tecnologias(texto):
    """Convierte JSON o CSV de tecnologías en una lista."""
    if not texto:
        return []
    texto = texto.strip()
    if texto.startswith('['):
        try:
            return json.loads(texto)
        except (json.JSONDecodeError, TypeError):
            pass
    return [tecnologia.strip() for tecnologia in texto.split(',')
            if tecnologia.strip()]


def url_http_valida(valor):
    """Indica si una URL tiene esquema HTTP(S) y un host."""
    if not isinstance(valor, str) or not valor.strip():
        return False
    try:
        partes = urlsplit(valor.strip())
        return partes.scheme.lower() in ('http', 'https') and bool(partes.hostname)
    except ValueError:
        return False


def parsear_agenda(texto):
    """Convierte la agenda guardada como JSON en filas de hora y actividad.

    Devuelve (actividades, texto_libre). Si el texto es una lista JSON, `actividades`
    trae un diccionario {'hora', 'item'} por cada elemento con contenido y `texto_libre`
    queda vacío. Si no es una lista JSON válida, `actividades` queda vacía y `texto_libre`
    trae el texto tal cual, para mostrarlo sin romper la página.
    """
    texto = (texto or '').strip()
    if not texto:
        return [], ''
    try:
        datos = json.loads(texto)
    except (json.JSONDecodeError, TypeError):
        return [], texto
    if not isinstance(datos, list):
        return [], texto
    actividades = []
    for elemento in datos:
        if isinstance(elemento, dict):
            hora = str(elemento.get('hora') or '').strip()
            item = str(elemento.get('item') or '').strip()
        else:
            hora = ''
            item = '' if elemento is None else str(elemento).strip()
        if item:
            actividades.append({'hora': hora, 'item': item})
    return actividades, ''


def procesar_evento(row):
    """Añade campos calculados a un evento."""
    evento = dict(row)
    try:
        fecha = datetime.strptime(str(evento['fecha']), '%Y-%m-%d')
        evento['fecha_dia'] = fecha.day
        evento['fecha_mes'] = _MESES_ES[fecha.month - 1].upper()
    except (KeyError, TypeError, ValueError):
        evento['fecha_dia'] = '--'
        evento['fecha_mes'] = '---'
    evento['inscrito'] = bool(evento.get('inscrito'))
    libres = evento.get('cupos_libres')
    # Sin límite de cupos es None. Un evento lleno tiene 0, que no es lo mismo que infinito.
    evento['cupos_libres'] = '∞' if libres is None else libres
    evento['agenda_items'], evento['agenda_texto'] = parsear_agenda(evento.get('agenda'))
    return evento


def con_tiempo_relativo(filas):
    """Convierte filas en diccionarios con el campo tiempo_relativo calculado."""
    resultado = []
    for fila in filas:
        item = dict(fila)
        item['tiempo_relativo'] = tiempo_relativo(item['creado_en'])
        resultado.append(item)
    return resultado
