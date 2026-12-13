"""
Pruebas del Issue #286: eliminar mi cuenta (RF-23).
Siguen los escenarios de features/eliminar-cuenta.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.rutas import ajustes  # noqa: E402
from backend.servicios import cuentas  # noqa: E402

PASSWORD = 'clave-segura-1'
NOMBRE = 'Zulema Ortiz'
ZULEMA, BETO, ADMIN = 1, 2, 3
CORREOS = {ZULEMA: 'zulema@test.edu', BETO: 'beto@test.edu', ADMIN: 'admin@test.edu'}

DATOS = f"""
INSERT INTO publicaciones (id, autor_id, titulo, contenido, categoria) VALUES (1, 1, 'Mis apuntes', 'Texto', 'academico');
INSERT INTO publicaciones (id, autor_id, titulo, contenido, categoria) VALUES (2, 2, 'De Beto', 'Texto', 'academico');
INSERT INTO comentarios (publicacion_id, autor_id, contenido) VALUES (2, 1, 'Comentario de Z');
INSERT INTO foros (id, nombre) VALUES (1, 'Cálculo');
INSERT INTO preguntas_foro (id, foro_id, autor_id, titulo, contenido) VALUES (1, 1, 2, 'Duda', 'Texto');
INSERT INTO respuestas_foro (pregunta_id, autor_id, contenido, aceptada) VALUES (1, 1, 'Respuesta de Z', 1);
INSERT INTO proyectos (id, autor_id, titulo, descripcion) VALUES (1, 1, 'Proyecto Z', 'Texto');
INSERT INTO eventos (id, creador_id, titulo, fecha, organizador) VALUES (1, 1, 'Charla', '2099-01-01', '{NOMBRE}');
INSERT INTO eventos (id, creador_id, titulo, fecha, organizador) VALUES (2, 2, 'Feria', '2099-01-01', 'Semillero');
INSERT INTO inscripciones_evento (usuario_id, evento_id) VALUES (1, 2);
INSERT INTO conversaciones (id) VALUES (1);
INSERT INTO participantes_conversacion (conversacion_id, usuario_id) VALUES (1, 1), (1, 2);
INSERT INTO mensajes (conversacion_id, autor_id, contenido) VALUES (1, 1, 'Mensaje de Z'), (1, 2, 'Hola');
INSERT INTO seguidores (seguidor_id, seguido_id) VALUES (1, 2), (2, 1);
INSERT INTO guardados (usuario_id, publicacion_id) VALUES (1, 2);
INSERT INTO suscripciones_foro (usuario_id, foro_id) VALUES (1, 1);
INSERT INTO solicitudes_soporte (usuario_id, asunto, mensaje) VALUES (1, 'Ayuda', 'Soy Zulema');
INSERT INTO preferencias_notificacion (usuario_id, tipo, activa) VALUES (1, 'reaccion', 0);
INSERT INTO notificaciones (usuario_id, tipo, mensaje, url) VALUES
    (1, 'comentario', 'Beto comentó tu publicación.', '/post/1'),
    (2, 'seguidor', '{NOMBRE} comenzó a seguirte.', '/perfil/1'),
    (2, 'comentario', '{NOMBRE} comentó tu publicación.', '/post/2'),
    (2, 'reaccion', '{NOMBRE} reaccionó a tu publicación.', '/post/2'),
    (2, 'respuesta_foro', '{NOMBRE} respondió tu pregunta en el foro.', '/foros/1/pregunta/1'),
    (2, 'seguidor', 'Admin comenzó a seguirte.', '/perfil/3');
"""


class EliminarCuenta(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        clave = generate_password_hash(PASSWORD)
        with closing(sqlite3.connect(agora.DB)) as conn:
            conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
            for usuario, nombre, rol in ((ZULEMA, NOMBRE, 'estudiante'), (BETO, 'Beto', 'estudiante'),
                                         (ADMIN, 'Admin', 'admin')):
                conn.execute("""INSERT INTO usuarios (id, nombre, correo, password, carrera, universidad, bio, avatar_url, rol)
                                VALUES (?, ?, ?, ?, 'Astrofísica', 'Univalle', 'Biografía privada', 'uploads/avatares/z.jpg', ?)""",
                             (usuario, nombre, CORREOS[usuario], clave, rol))
            conn.executescript(DATOS)

    def consulta(self, sql, *parametros):
        with closing(sqlite3.connect(agora.DB)) as conn, conn:
            return conn.execute(sql, parametros).fetchall()

    def entrar(self, usuario, password=PASSWORD):
        cliente = agora.app.test_client()
        self.respuesta = cliente.post('/login', data={'correo': CORREOS[usuario], 'password': password})
        return cliente

    def eliminar(self, usuario=ZULEMA, password=PASSWORD, cliente=None):
        cliente = cliente or self.entrar(usuario)
        with mock.patch.object(ajustes.imagenes, 'borrar_imagen') as self.borrar_imagen:
            self.respuesta = cliente.post('/ajustes/eliminar-cuenta', data={'password': password})
        return cliente

    def html(self, cliente, ruta):
        return cliente.get(ruta, follow_redirects=True).get_data(as_text=True)

    # ── Escenario «Eliminar la cuenta» ──

    def test_elimina_la_cuenta_y_cierra_la_sesion(self):
        cliente = self.eliminar()
        self.assertEqual(self.respuesta.headers['Location'], '/login')
        self.assertIn('Tu cuenta se eliminó.', self.html(cliente, '/login'))
        self.assertEqual(cliente.get('/feed').headers['Location'], '/login')
        self.assertIsNone(cliente.get_cookie('agora_equipo'))
        self.entrar(ZULEMA)
        self.assertIn('El correo o la contraseña no son correctos', self.respuesta.get_data(as_text=True))

    def test_borra_los_datos_personales(self):
        self.eliminar()
        self.assertEqual(self.consulta("""SELECT nombre, correo, password, carrera, universidad, bio, avatar_url, activo
                                          FROM usuarios WHERE id = 1"""),
                         [('Cuenta eliminada', 'cuenta-eliminada-1', '', None, None, None, None, 0)])
        self.borrar_imagen.assert_called_once_with('uploads/avatares/z.jpg')
        for tabla in ('guardados', 'preferencias_notificacion', 'suscripciones_foro', 'inscripciones_evento',
                      'solicitudes_soporte'):
            with self.subTest(tabla=tabla):
                self.assertEqual(self.consulta(f'SELECT COUNT(*) FROM {tabla} WHERE usuario_id = 1'), [(0,)])
        self.assertEqual(self.consulta('SELECT COUNT(*) FROM seguidores'), [(0,)])

    def test_no_queda_el_nombre_ni_el_correo_en_ninguna_tabla(self):
        self.entrar(ZULEMA, 'equivocada')  # Deja un intento fallido con el correo.
        self.eliminar()
        with closing(sqlite3.connect(agora.DB)) as conn:
            volcado = '\n'.join(conn.iterdump())
        for dato in ('Zulema', 'zulema'):
            self.assertNotIn(dato, volcado)

    def test_el_correo_queda_libre_para_otra_cuenta(self):
        self.eliminar()
        agora.app.test_client().post('/registro', data={
            'nombre': 'Otra', 'correo': CORREOS[ZULEMA], 'carrera': 'Sistemas', 'universidad': 'Univalle',
            'password': PASSWORD, 'confirmar': PASSWORD, 'terminos': '1'})
        self.assertEqual(self.consulta('SELECT nombre FROM usuarios WHERE correo = ?', CORREOS[ZULEMA]), [('Otra',)])

    def test_nadie_puede_entrar_a_la_cuenta_eliminada(self):
        self.eliminar()
        for password in ('', ' ', PASSWORD):
            cliente = agora.app.test_client()
            cliente.post('/login', data={'correo': 'cuenta-eliminada-1', 'password': password})
            self.assertEqual(cliente.get('/feed').headers['Location'], '/login')

    def test_funciona_en_una_base_sin_todas_las_migraciones(self):
        cliente = self.entrar(ZULEMA)
        with closing(sqlite3.connect(agora.DB)) as conn:
            conn.executescript('DROP TABLE solicitudes_soporte; DROP TABLE intentos_acceso;')
        self.eliminar(cliente=cliente)
        self.assertEqual(self.respuesta.headers['Location'], '/login')

    def test_si_algo_falla_no_queda_a_medias(self):
        cliente = self.entrar(ZULEMA)
        with mock.patch.object(cuentas, '_quitar_nombre', side_effect=sqlite3.OperationalError('x')):
            with self.assertRaises(sqlite3.OperationalError):
                self.eliminar(cliente=cliente)
        self.assertEqual(self.consulta('SELECT nombre FROM usuarios WHERE id = 1'), [(NOMBRE,)])
        self.assertEqual(self.consulta('SELECT COUNT(*) FROM guardados'), [(1,)])

    # ── Escenario «Aviso antes de eliminar» ──

    def test_ajustes_explica_que_se_borra_y_que_se_queda(self):
        html = self.html(self.entrar(ZULEMA), '/ajustes')
        seccion = html[html.index('id="eliminar-cuenta"'):]
        for texto in ('Se borran', 'Se quedan', 'firmados como «Cuenta eliminada»', 'elimínalo antes',
                      'No se puede deshacer', 'data-confirmar="¿Eliminar tu cuenta?"'):
            with self.subTest(texto=texto):
                self.assertIn(texto, seccion)

    # ── Escenario «Contraseña incorrecta» ──

    def test_con_otra_contrasena_no_se_elimina(self):
        for password in ('equivocada', ''):
            with self.subTest(password=password):
                cliente = self.eliminar(password=password)
                self.assertEqual(self.respuesta.headers['Location'], '/ajustes#eliminar-cuenta')
                self.assertIn('La contraseña no es correcta. Tu cuenta no se eliminó.', self.html(cliente, '/ajustes'))
        self.assertEqual(self.consulta('SELECT nombre, activo FROM usuarios WHERE id = 1'), [(NOMBRE, 1)])

    def test_sin_sesion_no_hace_nada(self):
        respuesta = agora.app.test_client().post('/ajustes/eliminar-cuenta', data={'password': PASSWORD})
        self.assertEqual(respuesta.headers['Location'], '/login')

    # ── Escenario «Lo que publiqué se queda sin mi nombre» ──

    def test_el_contenido_se_queda_firmado_como_cuenta_eliminada(self):
        self.eliminar()
        beto = self.entrar(BETO)
        for ruta, contenido in (('/feed', 'Mis apuntes'), ('/post/1', 'Mis apuntes'), ('/post/2', 'Comentario de Z'),
                                ('/foros/1/pregunta/1', 'Respuesta de Z'), ('/portafolio/1', 'Proyecto Z'),
                                ('/mensajes/1', 'Mensaje de Z'), ('/mensajes', 'Hola'), ('/eventos/1', 'Charla')):
            with self.subTest(ruta=ruta):
                html = self.html(beto, ruta)
                self.assertIn(contenido, html)
                self.assertIn('Cuenta eliminada', html)
                self.assertNotIn('Zulema', html)

    def test_el_perfil_no_existe_ni_sale_en_las_busquedas(self):
        self.eliminar()
        beto = self.entrar(BETO)
        self.assertIn('Esa persona eliminó su cuenta.', self.html(beto, '/perfil/1'))
        self.assertNotIn('href="/perfil/1"', self.html(beto, '/explorar?q=eliminada&tipo=personas'))

    def test_los_avisos_de_otros_no_dicen_el_nombre(self):
        self.eliminar()
        self.assertEqual([f[0] for f in self.consulta('SELECT mensaje FROM notificaciones ORDER BY id')], [
            'Cuenta eliminada comentó tu publicación.', 'Cuenta eliminada reaccionó a tu publicación.',
            'Cuenta eliminada respondió tu pregunta en el foro.', 'Admin comenzó a seguirte.'])

    def test_el_chat_se_lee_pero_no_se_puede_escribir(self):
        self.eliminar()
        beto = self.entrar(BETO)
        html = self.html(beto, '/mensajes/1')
        self.assertIn('Puedes leer la conversación, pero no escribirle.', html)
        self.assertNotIn('id="inp-msg"', html)
        self.assertEqual(beto.post('/mensajes/1/enviar', data={'contenido': '¿Estás?'}).status_code, 403)
        self.assertEqual(self.consulta('SELECT COUNT(*) FROM mensajes'), [(2,)])

    def test_no_se_abre_un_chat_nuevo_con_una_cuenta_eliminada(self):
        self.eliminar()
        self.assertIn('No encontramos a esa persona.', self.html(self.entrar(ADMIN), '/mensajes/1'))
        self.assertEqual(self.consulta('SELECT COUNT(*) FROM conversaciones'), [(1,)])

    def test_el_administrador_no_la_puede_reactivar_ni_cambiar_de_rol(self):
        self.eliminar()
        admin = self.entrar(ADMIN)
        self.assertNotIn('Cuenta eliminada', self.html(admin, '/admin/usuarios'))
        admin.post('/admin/usuarios/1/estado', data={'accion': 'reactivar'})
        admin.post('/admin/usuarios/1/rol', data={'rol': 'admin'})
        self.assertEqual(self.consulta('SELECT activo, rol FROM usuarios WHERE id = 1'), [(0, 'estudiante')])

    # ── Escenario «Todos los dispositivos» ──

    def test_se_cierra_la_sesion_de_otro_dispositivo(self):
        otro = self.entrar(ZULEMA)
        self.eliminar()
        self.assertEqual(otro.get('/feed').headers['Location'], '/login')
        self.assertIn('Esa cuenta se eliminó.', self.html(otro, '/login'))

    def test_corta_las_conexiones_en_vivo(self):
        cliente = self.entrar(ZULEMA)
        en_vivo = agora.socketio.test_client(agora.app, flask_test_client=cliente)
        self.assertTrue(en_vivo.is_connected())
        with mock.patch.object(ajustes, 'desconectar_usuario') as desconectar:
            self.eliminar(cliente=cliente)
        desconectar.assert_called_once_with(agora.socketio, ZULEMA)

    # ── Escenario «Único administrador» ──

    def test_el_unico_administrador_no_se_puede_eliminar(self):
        cliente = self.eliminar(ADMIN)
        self.assertIn(cuentas.UNICO_ADMIN, self.html(cliente, '/ajustes'))
        self.assertEqual(self.consulta('SELECT nombre, activo FROM usuarios WHERE id = 3'), [('Admin', 1)])
        self.consulta("UPDATE usuarios SET rol = 'admin' WHERE id = 2")
        self.eliminar(ADMIN)
        self.assertEqual(self.consulta('SELECT nombre, activo FROM usuarios WHERE id = 3'), [('Cuenta eliminada', 0)])


if __name__ == '__main__':
    unittest.main()
