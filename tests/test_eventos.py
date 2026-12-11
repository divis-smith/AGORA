"""
Pruebas del Issue #108: crear, editar, eliminar e inscribirse a eventos (RNF-07, RF-27 a RF-31).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base temporal creada con scripts/esquema.sql; no tocan agora.db.
La agenda de los eventos ya tiene sus pruebas en test_eventos_agenda.py.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.nucleo.utilidades import procesar_evento  # noqa: E402

PASSWORD = 'clave-de-prueba'
SIN_CUPOS = 'Ya no quedan cupos en este evento.'

# id de cada cuenta de prueba, en el orden en que se crean.
ANA, BETO, CAMI, MODERADOR, ADMIN = 1, 2, 3, 4, 5
CUENTAS = [
    ('Ana', 'ana@test.edu', 'estudiante'),
    ('Beto', 'beto@test.edu', 'estudiante'),
    ('Cami', 'cami@test.edu', 'estudiante'),
    ('Mod', 'mod@test.edu', 'moderador'),
    ('Admin', 'admin@test.edu', 'admin'),
]


class EventosBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        for nombre, correo, rol in CUENTAS:
            conn.execute("INSERT INTO usuarios (nombre, correo, password, rol) VALUES (?,?,?,?)",
                         (nombre, correo, generate_password_hash(PASSWORD), rol))
        conn.commit()
        conn.close()

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def cliente(self, usuario_id):
        """Devuelve un cliente con la sesión iniciada de esa cuenta."""
        cliente = agora.app.test_client()
        cliente.post('/login', data={'correo': CUENTAS[usuario_id - 1][1], 'password': PASSWORD})
        return cliente

    def consulta(self, sql, parametros=()):
        conn = sqlite3.connect(agora.DB)
        conn.row_factory = sqlite3.Row
        try:
            return conn.execute(sql, parametros).fetchall()
        finally:
            conn.close()

    def crear_evento(self, creador=ANA, titulo='Charla de bienvenida', cupos=None):
        conn = sqlite3.connect(agora.DB)
        cursor = conn.execute(
            "INSERT INTO eventos (creador_id, titulo, categoria, fecha, hora_inicio, hora_fin, cupos) "
            "VALUES (?,?,?,?,?,?,?)",
            (creador, titulo, 'academico', '2099-05-01', '09:00', '10:00', cupos))
        conn.commit()
        conn.close()
        return cursor.lastrowid

    def inscribir(self, cliente, evento_id):
        return cliente.post(f'/eventos/{evento_id}/inscribir')

    def inscritos(self, evento_id):
        return {fila['usuario_id'] for fila in self.consulta(
            "SELECT usuario_id FROM inscripciones_evento WHERE evento_id = ?", (evento_id,))}

    def evento(self, evento_id):
        filas = self.consulta("SELECT * FROM eventos WHERE id = ?", (evento_id,))
        return filas[0] if filas else None


class CrearEventoTest(EventosBase):
    def publicar(self, cliente=None, **cambios):
        datos = {'titulo': 'Hackathon', 'descripcion': 'Un día de retos', 'categoria': 'academico',
                 'fecha': '2099-06-01', 'hora_inicio': '08:00', 'hora_fin': '12:00',
                 'lugar': 'Auditorio', 'cupos': '30', 'organizador': 'Semillero'}
        datos.update(cambios)
        return (cliente or self.cliente(ANA)).post('/nuevo-evento', data=datos, follow_redirects=True)

    def test_crear_un_evento_lo_guarda_con_sus_datos_y_su_creador(self):
        html = self.publicar().get_data(as_text=True)
        self.assertIn('¡Evento publicado!', html)
        evento = self.consulta("SELECT * FROM eventos")[0]
        self.assertEqual((evento['titulo'], evento['categoria'], evento['fecha'], evento['lugar']),
                         ('Hackathon', 'academico', '2099-06-01', 'Auditorio'))
        self.assertEqual((evento['hora_inicio'], evento['hora_fin'], evento['cupos']), ('08:00', '12:00', 30))
        self.assertEqual(evento['creador_id'], ANA)

    def test_el_evento_creado_aparece_en_la_lista(self):
        self.publicar(titulo='Feria de proyectos')
        self.assertIn('Feria de proyectos', self.cliente(BETO).get('/eventos').get_data(as_text=True))

    def test_sin_titulo_o_sin_fecha_no_se_crea(self):
        for campo in ('titulo', 'fecha'):
            with self.subTest(campo=campo):
                html = self.publicar(**{campo: ''}).get_data(as_text=True)
                self.assertIn('El título y la fecha son obligatorios.', html)
        self.assertEqual(self.consulta("SELECT COUNT(*) AS n FROM eventos")[0]['n'], 0)

    def test_una_categoria_desconocida_se_guarda_como_academico(self):
        self.publicar(categoria='inventada')
        self.assertEqual(self.consulta("SELECT categoria FROM eventos")[0]['categoria'], 'academico')

    def test_sin_cupos_el_evento_queda_sin_limite(self):
        self.publicar(cupos='')
        self.assertIsNone(self.consulta("SELECT cupos FROM eventos")[0]['cupos'])

    def test_sin_sesion_no_se_puede_crear(self):
        respuesta = agora.app.test_client().post('/nuevo-evento', data={'titulo': 'X', 'fecha': '2099-01-01'})
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(respuesta.location.endswith('/login'))
        self.assertEqual(self.consulta("SELECT COUNT(*) AS n FROM eventos")[0]['n'], 0)


class EditarEventoTest(EventosBase):
    def editar(self, cliente, evento_id, **cambios):
        datos = {'titulo': 'Charla nueva', 'descripcion': '', 'categoria': 'cultural', 'fecha': '2099-07-01',
                 'hora_inicio': '10:00', 'hora_fin': '11:00', 'lugar': 'Sala 2', 'organizador': '', 'cupos': '20'}
        datos.update(cambios)
        return cliente.post(f'/eventos/{evento_id}/editar', data=datos, follow_redirects=True)

    def test_el_creador_edita_su_evento(self):
        evento_id = self.crear_evento()
        html = self.editar(self.cliente(ANA), evento_id).get_data(as_text=True)
        self.assertIn('Evento actualizado.', html)
        evento = self.evento(evento_id)
        self.assertEqual((evento['titulo'], evento['categoria'], evento['fecha'], evento['cupos']),
                         ('Charla nueva', 'cultural', '2099-07-01', 20))

    def test_solo_el_creador_puede_editar(self):
        evento_id = self.crear_evento()
        for usuario in (BETO, MODERADOR, ADMIN):
            with self.subTest(usuario=CUENTAS[usuario - 1][0]):
                html = self.editar(self.cliente(usuario), evento_id).get_data(as_text=True)
                self.assertIn('Solo quien creó el evento puede editarlo. Si ves un error, escríbele un mensaje.', html)
                self.assertEqual(self.evento(evento_id)['titulo'], 'Charla de bienvenida')

    def test_quien_no_es_el_creador_no_ve_el_formulario(self):
        evento_id = self.crear_evento()
        respuesta = self.cliente(BETO).get(f'/eventos/{evento_id}/editar')
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(respuesta.location.endswith(f'/eventos/{evento_id}'))
        self.assertEqual(self.cliente(ANA).get(f'/eventos/{evento_id}/editar').status_code, 200)

    def test_editar_un_evento_que_no_existe(self):
        html = self.editar(self.cliente(ANA), 999).get_data(as_text=True)
        self.assertIn('No encontramos ese evento. Puede que lo hayan eliminado.', html)

    def test_editar_sin_titulo_no_cambia_nada(self):
        evento_id = self.crear_evento()
        html = self.editar(self.cliente(ANA), evento_id, titulo='').get_data(as_text=True)
        self.assertIn('El título y la fecha son obligatorios.', html)
        self.assertEqual(self.evento(evento_id)['titulo'], 'Charla de bienvenida')


class EliminarEventoTest(EventosBase):
    def eliminar(self, cliente, evento_id):
        return cliente.post(f'/eventos/{evento_id}/eliminar', follow_redirects=True)

    def test_el_creador_el_moderador_y_el_administrador_pueden_eliminar(self):
        for usuario in (ANA, MODERADOR, ADMIN):
            with self.subTest(usuario=CUENTAS[usuario - 1][0]):
                evento_id = self.crear_evento()
                html = self.eliminar(self.cliente(usuario), evento_id).get_data(as_text=True)
                self.assertIn('Evento eliminado.', html)
                self.assertIsNone(self.evento(evento_id))

    def test_otro_estudiante_no_puede_eliminar(self):
        evento_id = self.crear_evento()
        html = self.eliminar(self.cliente(BETO), evento_id).get_data(as_text=True)
        self.assertIn('Solo quien creó el evento o el equipo de moderación pueden eliminarlo.', html)
        self.assertIsNotNone(self.evento(evento_id))

    def test_eliminar_el_evento_borra_tambien_sus_inscripciones(self):
        evento_id = self.crear_evento()
        self.inscribir(self.cliente(BETO), evento_id)
        self.assertEqual(self.inscritos(evento_id), {BETO})
        self.eliminar(self.cliente(ANA), evento_id)
        self.assertEqual(self.inscritos(evento_id), set())

    def test_eliminar_un_evento_que_no_existe(self):
        html = self.eliminar(self.cliente(ANA), 999).get_data(as_text=True)
        self.assertIn('No encontramos ese evento. Puede que lo hayan eliminado.', html)

    def test_eliminar_solo_acepta_post(self):
        evento_id = self.crear_evento()
        self.assertEqual(self.cliente(ANA).get(f'/eventos/{evento_id}/eliminar').status_code, 405)
        self.assertIsNotNone(self.evento(evento_id))


class InscripcionTest(EventosBase):
    def test_inscribirse_a_un_evento(self):
        evento_id = self.crear_evento(cupos=3)
        respuesta = self.inscribir(self.cliente(BETO), evento_id)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.get_json(), {'ok': True, 'inscrito': True, 'cupos_libres': 2})
        self.assertEqual(self.inscritos(evento_id), {BETO})

    def test_pulsar_otra_vez_cancela_la_inscripcion(self):
        evento_id = self.crear_evento(cupos=3)
        cliente = self.cliente(BETO)
        self.inscribir(cliente, evento_id)
        respuesta = self.inscribir(cliente, evento_id)
        self.assertEqual(respuesta.get_json(), {'ok': True, 'inscrito': False, 'cupos_libres': 3})
        self.assertEqual(self.inscritos(evento_id), set())

    def test_cupo_lleno(self):
        evento_id = self.crear_evento(cupos=1)
        self.inscribir(self.cliente(BETO), evento_id)

        respuesta = self.inscribir(self.cliente(CAMI), evento_id)

        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(respuesta.get_json(), {'ok': False, 'error': SIN_CUPOS})
        self.assertEqual(self.inscritos(evento_id), {BETO})

    def test_cancelar_la_inscripcion_libera_el_cupo(self):
        evento_id = self.crear_evento(cupos=1)
        beto = self.cliente(BETO)
        self.inscribir(beto, evento_id)
        self.assertEqual(self.inscribir(self.cliente(CAMI), evento_id).status_code, 400)

        self.inscribir(beto, evento_id)  # Beto cancela
        respuesta = self.inscribir(self.cliente(CAMI), evento_id)

        self.assertEqual(respuesta.get_json(), {'ok': True, 'inscrito': True, 'cupos_libres': 0})
        self.assertEqual(self.inscritos(evento_id), {CAMI})

    def test_quien_ya_esta_inscrito_puede_cancelar_aunque_el_evento_este_lleno(self):
        evento_id = self.crear_evento(cupos=1)
        beto = self.cliente(BETO)
        self.inscribir(beto, evento_id)
        respuesta = self.inscribir(beto, evento_id)
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(respuesta.get_json()['inscrito'])

    def test_un_evento_sin_limite_de_cupos_acepta_a_todos(self):
        evento_id = self.crear_evento(cupos=None)
        for usuario in (ANA, BETO, CAMI, MODERADOR, ADMIN):
            respuesta = self.inscribir(self.cliente(usuario), evento_id)
            self.assertEqual(respuesta.status_code, 200)
            self.assertEqual(respuesta.get_json(), {'ok': True, 'inscrito': True, 'cupos_libres': None})
        self.assertEqual(len(self.inscritos(evento_id)), 5)

    def test_inscribirse_a_un_evento_que_no_existe(self):
        respuesta = self.inscribir(self.cliente(BETO), 999)
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(respuesta.get_json(), {'ok': False, 'error': 'No encontramos ese evento. Puede que lo hayan eliminado.'})

    def test_sin_sesion_no_se_puede_inscribir(self):
        evento_id = self.crear_evento()
        respuesta = self.inscribir(agora.app.test_client(), evento_id)
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(self.inscritos(evento_id), set())

    def test_los_inscritos_aparecen_en_la_lista_de_participantes(self):
        evento_id = self.crear_evento(cupos=5)
        self.inscribir(self.cliente(BETO), evento_id)
        self.inscribir(self.cliente(CAMI), evento_id)
        html = self.cliente(ANA).get(f'/eventos/{evento_id}/participantes').get_data(as_text=True)
        self.assertIn('Beto', html)
        self.assertIn('Cami', html)


class CuposLibresEnPantallaTest(EventosBase):
    def test_un_evento_sin_limite_muestra_infinito(self):
        self.assertEqual(procesar_evento({'fecha': '2099-05-01', 'cupos_libres': None})['cupos_libres'], '∞')

    def test_un_evento_lleno_muestra_cero_y_no_infinito(self):
        self.assertEqual(procesar_evento({'fecha': '2099-05-01', 'cupos_libres': 0})['cupos_libres'], 0)

    def test_la_lista_muestra_los_cupos_libres_de_un_evento_lleno(self):
        evento_id = self.crear_evento(cupos=1)
        self.inscribir(self.cliente(BETO), evento_id)
        html = self.cliente(CAMI).get('/eventos').get_data(as_text=True)
        self.assertIn('<strong>0</strong>', html)
        self.assertNotIn('∞', html)


if __name__ == '__main__':
    unittest.main()
