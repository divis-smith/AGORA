"""
Pruebas del Issue #101: validar fecha, hora y cupos de un evento (RF-27, RF-28).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import date, datetime, timezone
from unittest import mock
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.servicios import eventos as servicio  # noqa: E402

CORREO = 'ana@test.edu'
PASSWORD = 'clave-de-prueba'
HOY = date(2026, 12, 8)


class ValidarEventoTest(unittest.TestCase):
    def validar(self, fecha='2026-12-20', inicio='', fin='', cupos='', **resto):
        return servicio.validar(fecha, inicio, fin, cupos, hoy=HOY, **resto)

    def test_un_evento_correcto_devuelve_sus_datos_limpios(self):
        self.assertEqual(self.validar('2026-12-20', '09:00', '11:30', '40'),
                         ('2026-12-20', '09:00', '11:30', 40))

    def test_hoy_es_una_fecha_valida(self):
        self.assertEqual(self.validar('2026-12-08')[0], '2026-12-08')

    def test_hoy_se_calcula_con_la_hora_de_colombia_y_no_la_del_servidor(self):
        # 02:00 UTC del 9 de diciembre son las 9 p. m. del 8 en Colombia.
        ahora = datetime(2026, 12, 9, 2, 0, tzinfo=timezone.utc)
        with mock.patch.object(servicio, '_ahora_utc', return_value=ahora):
            self.assertEqual(servicio.hoy_colombia(), date(2026, 12, 8))
            self.assertEqual(servicio.validar('2026-12-08', '', '', '')[0], '2026-12-08')
            with self.assertRaisesRegex(ValueError, 'no puede ser anterior a hoy'):
                servicio.validar('2026-12-07', '', '', '')

    def test_pasada_la_medianoche_de_colombia_hoy_cambia_de_dia(self):
        ahora = datetime(2026, 12, 9, 5, 0, tzinfo=timezone.utc)  # 00:00 en Colombia
        with mock.patch.object(servicio, '_ahora_utc', return_value=ahora):
            self.assertEqual(servicio.hoy_colombia(), date(2026, 12, 9))
            with self.assertRaisesRegex(ValueError, 'no puede ser anterior a hoy'):
                servicio.validar('2026-12-08', '', '', '')

    def test_una_fecha_de_ayer_se_rechaza(self):
        with self.assertRaisesRegex(ValueError, 'no puede ser anterior a hoy'):
            self.validar('2026-12-07')

    def test_una_fecha_con_formato_raro_o_imposible_se_rechaza(self):
        for fecha in ('', '20/12/2026', '2026-13-01', '2026-02-30', 'mañana'):
            with self.subTest(fecha=fecha):
                with self.assertRaisesRegex(ValueError, 'no es válida'):
                    self.validar(fecha)

    def test_al_editar_se_acepta_una_fecha_pasada_si_no_se_cambio(self):
        self.assertEqual(self.validar('2026-01-10', fecha_actual='2026-01-10')[0], '2026-01-10')

    def test_al_editar_se_rechaza_cambiar_a_una_fecha_pasada(self):
        with self.assertRaisesRegex(ValueError, 'no puede ser anterior a hoy'):
            self.validar('2026-01-09', fecha_actual='2026-01-10')

    def test_la_hora_de_fin_antes_de_la_de_inicio_se_rechaza(self):
        with self.assertRaisesRegex(ValueError, 'La hora de fin debe ser posterior a la de inicio.'):
            self.validar(inicio='10:00', fin='09:00')

    def test_la_hora_de_fin_igual_a_la_de_inicio_se_rechaza(self):
        with self.assertRaisesRegex(ValueError, 'posterior a la de inicio'):
            self.validar(inicio='10:00', fin='10:00')

    def test_las_horas_son_opcionales(self):
        self.assertEqual(self.validar(inicio='10:00')[1:3], ('10:00', None))
        self.assertEqual(self.validar(fin='10:00')[1:3], (None, '10:00'))
        self.assertEqual(self.validar()[1:3], (None, None))

    def test_una_hora_que_no_existe_se_rechaza(self):
        for hora in ('25:00', '10:75', 'tarde'):
            with self.subTest(hora=hora):
                with self.assertRaisesRegex(ValueError, 'La hora del evento no es válida'):
                    self.validar(inicio=hora)

    def test_las_horas_con_segundos_tambien_se_aceptan(self):
        self.assertEqual(self.validar(inicio='09:00:00', fin='10:00:00')[1:3], ('09:00:00', '10:00:00'))

    def test_cupos_vacios_significan_sin_limite(self):
        for vacio in ('', '   ', None):
            with self.subTest(cupos=vacio):
                self.assertIsNone(self.validar(cupos=vacio)[3])

    def test_cupos_que_no_son_un_entero_mayor_que_cero_se_rechazan(self):
        for cupos in ('0', '-5', '2.5', 'diez', '²'):
            with self.subTest(cupos=cupos):
                with self.assertRaisesRegex(ValueError, 'entero mayor que cero'):
                    self.validar(cupos=cupos)

    def test_cupos_menores_que_los_inscritos_se_rechazan_con_su_numero(self):
        with self.assertRaisesRegex(ValueError, 'Los cupos no pueden ser menores que los 8 inscritos.'):
            self.validar(cupos='5', inscritos=8)

    def test_cupos_iguales_a_los_inscritos_se_aceptan(self):
        self.assertEqual(self.validar(cupos='8', inscritos=8)[3], 8)


class FormulariosDeEventosTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        for nombre, correo in (('Ana', CORREO), ('Beto', 'beto@test.edu'), ('Cami', 'cami@test.edu'),
                               ('Dani', 'dani@test.edu')):
            conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)",
                         (nombre, correo, generate_password_hash(PASSWORD)))
        # Evento 1: de Ana, en el futuro, con 2 inscritos. Evento 2: de Ana, ya pasó.
        conn.execute("INSERT INTO eventos (creador_id, titulo, fecha, hora_inicio, hora_fin, cupos) "
                     "VALUES (1, 'Charla', '2099-05-01', '09:00', '10:00', 10)")
        conn.execute("INSERT INTO eventos (creador_id, titulo, fecha) VALUES (1, 'Charla vieja', '2020-05-01')")
        conn.executemany("INSERT INTO inscripciones_evento (evento_id, usuario_id) VALUES (1, ?)", [(2,), (3,)])
        conn.commit()
        conn.close()

        self.client = agora.app.test_client()
        self.client.post('/login', data={'correo': CORREO, 'password': PASSWORD})

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def _eventos(self):
        conn = sqlite3.connect(agora.DB)
        try:
            return conn.execute("SELECT titulo, fecha, hora_inicio, hora_fin, cupos FROM eventos ORDER BY id").fetchall()
        finally:
            conn.close()

    def _crear(self, **datos):
        base = {'titulo': 'Nuevo', 'fecha': '2099-06-01'}
        return self.client.post('/nuevo-evento', data={**base, **datos}, follow_redirects=True)

    def _editar(self, evento_id=1, **datos):
        base = {'titulo': 'Charla', 'fecha': '2099-05-01', 'hora_inicio': '09:00', 'hora_fin': '10:00',
                'cupos': '10'}
        return self.client.post(f'/eventos/{evento_id}/editar', data={**base, **datos}, follow_redirects=True)

    # --- Crear ---

    def test_crear_con_fecha_de_ayer_muestra_el_mensaje_y_no_crea_el_evento(self):
        html = self._crear(fecha='2020-01-01').get_data(as_text=True)
        self.assertIn('La fecha del evento no puede ser anterior a hoy.', html)
        self.assertEqual(len(self._eventos()), 2)

    def test_crear_con_hora_de_fin_antes_de_la_de_inicio_muestra_el_mensaje_y_no_crea_el_evento(self):
        html = self._crear(hora_inicio='10:00', hora_fin='09:00').get_data(as_text=True)
        self.assertIn('La hora de fin debe ser posterior a la de inicio.', html)
        self.assertEqual(len(self._eventos()), 2)

    def test_crear_con_cupos_invalidos_no_crea_el_evento(self):
        for cupos in ('0', '-3', 'muchos'):
            with self.subTest(cupos=cupos):
                html = self._crear(cupos=cupos).get_data(as_text=True)
                self.assertIn('entero mayor que cero', html)
        self.assertEqual(len(self._eventos()), 2)

    def test_crear_un_evento_correcto_lo_guarda(self):
        html = self._crear(hora_inicio='09:00', hora_fin='11:00', cupos='30').get_data(as_text=True)
        self.assertIn('¡Evento publicado!', html)
        self.assertEqual(self._eventos()[-1], ('Nuevo', '2099-06-01', '09:00', '11:00', 30))

    def test_crear_sin_cupos_deja_el_evento_sin_limite(self):
        self._crear()
        self.assertIsNone(self._eventos()[-1][4])

    # --- Editar ---

    def test_editar_con_cupos_menores_que_los_inscritos_muestra_el_mensaje_y_no_cambia_los_cupos(self):
        html = self._editar(cupos='1').get_data(as_text=True)
        self.assertIn('Los cupos no pueden ser menores que los 2 inscritos.', html)
        self.assertEqual(self._eventos()[0][4], 10)

    def test_editar_con_fecha_pasada_o_con_horas_al_reves_no_guarda_nada(self):
        casos = [({'fecha': '2020-01-01'}, 'no puede ser anterior a hoy'),
                 ({'hora_inicio': '11:00', 'hora_fin': '10:00'}, 'posterior a la de inicio')]
        for datos, mensaje in casos:
            with self.subTest(datos=datos):
                self.assertIn(mensaje, self._editar(**datos).get_data(as_text=True))
        self.assertEqual(self._eventos()[0], ('Charla', '2099-05-01', '09:00', '10:00', 10))

    def test_al_fallar_el_formulario_conserva_lo_que_la_persona_escribio(self):
        html = self._editar(titulo='Titulo nuevo', cupos='1').get_data(as_text=True)
        self.assertIn('value="Titulo nuevo"', html)
        self.assertIn('value="1"', html)

    def test_editar_con_datos_correctos_guarda_los_cambios(self):
        html = self._editar(titulo='Charla 2', cupos='2', hora_fin='11:00').get_data(as_text=True)
        self.assertIn('Evento actualizado correctamente.', html)
        self.assertEqual(self._eventos()[0], ('Charla 2', '2099-05-01', '09:00', '11:00', 2))

    def test_un_evento_que_ya_paso_se_puede_editar_sin_cambiar_su_fecha(self):
        html = self._editar(evento_id=2, titulo='Charla vieja corregida', fecha='2020-05-01',
                            hora_inicio='', hora_fin='', cupos='').get_data(as_text=True)
        self.assertIn('Evento actualizado correctamente.', html)
        self.assertEqual(self._eventos()[1][0], 'Charla vieja corregida')


if __name__ == '__main__':
    unittest.main()
