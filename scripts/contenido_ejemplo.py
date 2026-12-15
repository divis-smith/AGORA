"""
contenido_ejemplo.py — Contenido de ejemplo para el sitio publicado (Issue #334).

En el plan gratis de Render la base se borra cada vez que el servicio se duerme, se reinicia o
se despliega. Con EJEMPLO_PASSWORD definida, scripts/iniciar_contenedor.py carga este contenido
al crear la base, para que el sitio no quede vacío.

No es lo mismo que datos_demo.py, que es solo para trabajar en local: aquí no está ninguna de
esas cuentas y la contraseña no está en el repositorio, sale de EJEMPLO_PASSWORD. Las personas
son inventadas y sus correos usan el dominio reservado .example, que no puede existir.
"""

import json
from datetime import datetime, timedelta, timezone

from werkzeug.security import generate_password_hash

from backend.servicios.publicaciones import extraer_hashtags

MIN_PASSWORD = 8
DOMINIO = 'agora.example'
UNIVERSIDAD = 'Universidad del Valle'

# (clave, nombre, carrera, semestre, bio, rol). El correo es clave@agora.example.
USUARIOS = [
    ('camila', 'Camila Ríos', 'Tecnología en Desarrollo de Software', 4, 'Frontend, café y listas de pendientes.', 'estudiante'),
    ('mateo', 'Mateo Salazar', 'Tecnología en Desarrollo de Software', 5, 'Python, bases de datos y fútbol los domingos.', 'estudiante'),
    ('daniela', 'Daniela Ospina', 'Contaduría Pública', 6, 'Números de día, series de noche.', 'estudiante'),
    ('samuel', 'Samuel Herrera', 'Ingeniería Industrial', 3, 'Aprendiendo a optimizar todo, menos el sueño.', 'estudiante'),
    ('isabella', 'Isabella Montoya', 'Trabajo Social', 7, 'Me gusta organizar cosas con la gente.', 'estudiante'),
    ('tomas', 'Tomás Guerrero', 'Tecnología en Electrónica', 4, 'Arduino, cables y más cables.', 'estudiante'),
    ('luciana', 'Luciana Vélez', 'Administración de Empresas', 2, 'Emprendiendo mientras estudio.', 'estudiante'),
    ('moderacion', 'Equipo de moderación', None, None, 'Cuidamos que la plaza sea un buen lugar para todos.', 'moderador'),
]

SEGUIDORES = [
    ('camila', 'mateo'), ('camila', 'isabella'), ('camila', 'tomas'), ('mateo', 'camila'),
    ('mateo', 'tomas'), ('daniela', 'luciana'), ('daniela', 'camila'), ('samuel', 'mateo'),
    ('samuel', 'daniela'), ('isabella', 'camila'), ('tomas', 'mateo'), ('luciana', 'daniela'),
    ('luciana', 'isabella'),
]

# (clave, autor, título, contenido, categoría, anónima, horas desde que se publicó)
PUBLICACIONES = [
    ('liate', 'mateo', 'Resumen: integración por partes y la regla LIATE',
     'Para elegir u, sigue este orden: Logarítmicas, Inversas trigonométricas, Algebraicas, '
     'Trigonométricas y Exponenciales. Lo que aparezca primero es u y el resto es dv. '
     'Luego aplica: ∫ u dv = uv − ∫ v du. #calculo #estudio', 'academico', 0, 1),
    ('codigo', 'camila', 'Cuando el código funciona y no sabes por qué',
     'Antes: «no funciona y no sé por qué». Ahora: «funciona y no sé por qué». '
     'Nadie toque nada 💀 #programacion #memes', 'meme', 0, 2),
    ('exponer', 'isabella', '5 tips para una buena exposición',
     '1) Practica en voz alta y con reloj.\n2) Apréndete bien la introducción.\n'
     '3) Mira al público, no a la pantalla.\n4) Habla despacio.\n'
     '5) Ten un plan B por si falla el internet. #exposiciones #estudio', 'academico', 0, 4),
    ('grupo', 'samuel', '¿Alguien para grupo de estudio de estadística?',
     'Busco dos o tres personas para repasar probabilidad los martes en la tarde. '
     'Escríbanme por mensajes. #estudio', 'foro', 0, 6),
    ('riego', 'tomas', 'Mi sistema de riego automático ya funciona',
     'Un sensor de humedad, un Arduino y una bomba pequeña. La mata de la casa por fin '
     'sobrevive a los parciales. Lo dejé en mi portafolio. #arduino #proyectos', 'portafolio', 0, 9),
    ('nervios', 'daniela', '¿Cómo manejan los nervios antes de un parcial?',
     'Estudio, me lo sé, y al ver la hoja se me olvida todo. ¿Qué les funciona a ustedes?',
     'general', 1, 12),
    ('presupuesto', 'daniela', 'Plantilla sencilla para controlar los gastos del semestre',
     'Tres columnas: fijo, variable y gustos. Anoten todo durante un mes y van a ver a dónde '
     'se va la plata. #finanzas', 'general', 0, 20),
    ('git', 'camila', 'Los 6 comandos de Git que uso todos los días',
     'git status, git pull, git switch -c, git add, git commit y git push. Con esos seis '
     'pueden trabajar en equipo sin pisarse. #programacion #git', 'academico', 0, 26),
    ('lunes', 'luciana', 'Clase de 7 a. m. un lunes: un documental de supervivencia',
     'Capítulo uno: el estudiante encuentra café. #memes', 'meme', 0, 30),
    ('emprender', 'luciana', 'Lo que aprendí vendiendo galletas en la sede',
     'Pregunten antes de producir, anoten cada venta y no fíen el primer mes. '
     '#emprendimiento #proyectos', 'general', 0, 48),
]

# (publicación, autor, comentario)
COMENTARIOS = [
    ('liate', 'samuel', 'Me salvaste, justo estaba trabado con las logarítmicas.'),
    ('liate', 'camila', '¿Y cuando hay que aplicarla dos veces?'),
    ('liate', 'mateo', 'Igual: conserva la misma elección de u en la segunda vuelta.'),
    ('codigo', 'mateo', 'Regla de oro: si funciona, commit.'),
    ('codigo', 'tomas', 'Con los circuitos pasa lo mismo 😂'),
    ('exponer', 'luciana', 'El número 5 me pasó la semana pasada.'),
    ('exponer', 'daniela', 'Practicar con reloj cambia todo.'),
    ('grupo', 'daniela', 'Yo me apunto, te escribo.'),
    ('riego', 'mateo', '¿Cada cuánto lee el sensor?'),
    ('riego', 'tomas', 'Cada diez minutos, para no gastar batería.'),
    ('nervios', 'isabella', 'Respirar hondo y empezar por el punto más fácil.'),
    ('git', 'samuel', 'Agrego git log --oneline para no perderse.'),
]

# (publicación, quiénes reaccionaron)
REACCIONES = [
    ('liate', ('camila', 'samuel', 'daniela', 'tomas', 'luciana')),
    ('codigo', ('mateo', 'tomas', 'samuel', 'luciana', 'isabella', 'daniela')),
    ('exponer', ('camila', 'luciana', 'daniela')),
    ('riego', ('mateo', 'camila', 'isabella', 'samuel')),
    ('nervios', ('isabella', 'samuel')),
    ('presupuesto', ('luciana', 'samuel')),
    ('git', ('mateo', 'tomas', 'samuel')),
    ('lunes', ('camila', 'mateo', 'daniela')),
    ('emprender', ('daniela', 'isabella')),
]

# (nombre, descripción, categoría)
FOROS = [
    ('Cálculo', 'Dudas, apuntes y recursos de límites, derivadas e integrales.', 'matematicas'),
    ('Programación', 'Python, bases de datos, proyectos y errores que no te dejan dormir.', 'sistemas'),
    ('Electrónica y robótica', 'Arduino, sensores, circuitos y proyectos con las manos.', 'sistemas'),
    ('Métodos de estudio', 'Cómo organizarse, estudiar mejor y preparar exposiciones.', 'academico'),
    ('Vida universitaria', 'Tips, experiencias y todo lo que pasa en la sede.', 'campus'),
]

# (clave, foro, autor, tipo, título, contenido, anónima, horas)
PREGUNTAS = [
    ('sustitucion', 'Cálculo', 'samuel', 'duda', '¿Cómo sé si una integral sale por sustitución o por partes?',
     'Siempre empiezo por la que no es y pierdo mucho tiempo.', 0, 5),
    ('limites', 'Cálculo', 'camila', 'recurso', 'Lista de límites notables para repasar',
     'sen(x)/x tiende a 1 y (1 − cos x)/x tiende a 0 cuando x tiende a 0. ¿Cuáles agregarían?', 0, 22),
    ('join', 'Programación', 'luciana', 'pregunta', '¿Cuál es la diferencia entre INNER JOIN y LEFT JOIN?',
     'En clase quedó claro, pero en el ejercicio me salen menos filas de las que esperaba.', 0, 3),
    ('flask', 'Programación', 'tomas', 'debate', '¿Con qué empezarían a aprender desarrollo web?',
     'Ya sé lo básico de Python y quiero hacer una página para mis proyectos.', 0, 28),
    ('sensor', 'Electrónica y robótica', 'mateo', 'pregunta', '¿Por qué mi sensor da valores que saltan?',
     'Lo tengo en un pin analógico y sin mover nada cambia la lectura.', 0, 10),
    ('organizar', 'Métodos de estudio', 'daniela', 'debate', '¿Estudian mejor solos o en grupo?', None, 0, 15),
    ('primer', 'Vida universitaria', 'luciana', 'pregunta', '¿Qué consejo le darían a alguien de primer semestre?',
     None, 1, 33),
]

# (pregunta, autor, respuesta, aceptada, quiénes votaron a favor)
RESPUESTAS = [
    ('sustitucion', 'mateo', 'Busca si una parte es la derivada de otra: ahí va sustitución. Si es un producto '
     'de dos funciones que no tienen que ver entre sí, prueba por partes.', 1, ('samuel', 'camila', 'daniela')),
    ('sustitucion', 'camila', 'Con la práctica se ve rápido. Haz diez seguidas de cada tipo.', 0, ('samuel',)),
    ('join', 'mateo', 'INNER JOIN solo trae las filas que coinciden en las dos tablas. LEFT JOIN trae todas las de '
     'la izquierda y deja NULL donde no hay pareja.', 1, ('luciana', 'camila', 'tomas')),
    ('flask', 'camila', 'HTML y CSS primero, y después Flask: con poco código ya tienes una página andando.', 0, ('tomas', 'mateo')),
    ('sensor', 'tomas', 'Revisa la tierra común y promedia varias lecturas. Casi siempre es ruido.', 1, ('mateo', 'samuel')),
    ('organizar', 'isabella', 'Sola para entender y en grupo para practicar.', 0, ('daniela', 'camila')),
    ('primer', 'isabella', 'Pregunten sin pena y no dejen todo para la semana de parciales.', 0, ('luciana', 'samuel')),
]

SUSCRIPCIONES = [
    ('camila', 'Programación'), ('camila', 'Cálculo'), ('mateo', 'Programación'), ('mateo', 'Cálculo'),
    ('tomas', 'Electrónica y robótica'), ('samuel', 'Cálculo'), ('daniela', 'Métodos de estudio'),
    ('luciana', 'Vida universitaria'), ('isabella', 'Vida universitaria'),
]

# (clave, autor, título, descripción, tecnologías, materia, estado, quiénes aplaudieron)
PROYECTOS = [
    ('riego', 'tomas', 'Riego automático para plantas', 'Mide la humedad de la tierra y enciende una bomba cuando hace falta.',
     ['Arduino', 'C++'], 'Electrónica · 2026', 'completado', ('mateo', 'camila', 'samuel')),
    ('biblioteca', 'mateo', 'Préstamos de una biblioteca', 'Registra libros, préstamos y devoluciones, con avisos de vencimiento.',
     ['Python', 'Flask', 'SQLite'], 'Bases de datos · 2026', 'completado', ('camila', 'daniela')),
    ('recetas', 'camila', 'Recetario con lo que hay en la nevera', 'Escribes los ingredientes que tienes y te sugiere recetas.',
     ['HTML', 'CSS', 'JavaScript'], 'Desarrollo web · 2026', 'en_desarrollo', ('luciana', 'mateo', 'isabella')),
    ('gastos', 'daniela', 'Control de gastos del semestre', 'Hoja de cálculo con resumen mensual y alertas cuando te pasas.',
     ['Excel'], 'Contabilidad · 2026', 'completado', ('luciana',)),
    ('turnos', 'samuel', 'Simulación de turnos en una cafetería', 'Compara cuánto espera la gente con una, dos o tres cajas.',
     ['Python'], 'Simulación · 2026', 'en_desarrollo', ('mateo',)),
]

# (proyecto, autor, comentario)
COMENTARIOS_PROYECTO = [
    ('riego', 'camila', 'Deberías publicar el paso a paso.'),
    ('recetas', 'daniela', 'Necesito esto a fin de mes 😅'),
    ('biblioteca', 'tomas', '¿Cómo calculas los vencimientos?'),
]

# (clave, creador, título, descripción, categoría, días desde hoy, inicio, fin, lugar, cupos, agenda, inscritos)
EVENTOS = [
    ('integrales', 'mateo', 'Jornada de estudio: integrales', 'Repasamos técnicas de integración y resolvemos '
     'ejercicios en grupo. Trae tus dudas.', 'academico', 3, '14:00', '16:00', 'Sala de estudio', 30,
     [('14:00', 'Repaso de técnicas'), ('14:45', 'Ejercicios en grupo'), ('15:40', 'Dudas')],
     ('samuel', 'camila', 'luciana', 'daniela')),
    ('ajedrez', 'samuel', 'Torneo relámpago de ajedrez', 'Partidas rápidas para todos los niveles.', 'deportivo',
     5, '10:00', '12:00', 'Cafetería', 16, None, ('mateo', 'tomas', 'camila')),
    ('muestra', 'camila', 'Muestra de proyectos estudiantiles', 'Trae tu proyecto, terminado o no, y cuéntanos qué '
     'aprendiste.', 'cultural', 9, '15:00', '18:00', 'Auditorio', 80,
     [('15:00', 'Apertura'), ('15:20', 'Recorrido por los proyectos'), ('17:30', 'Cierre')],
     ('tomas', 'mateo', 'daniela', 'luciana', 'isabella')),
    ('bienestar', 'isabella', 'Pausa activa y charla sobre el estrés', 'Una hora para moverse y hablar de cómo '
     'llevamos el semestre.', 'bienestar', 12, '11:00', '12:00', 'Zona verde', None, None, ('daniela', 'luciana')),
]

# (participantes, [(autor, texto)])
CONVERSACIONES = [
    (('camila', 'mateo'), [
        ('camila', '¿Ya miraste los comentarios del proyecto?'),
        ('mateo', 'Sí, hoy corrijo lo de los vencimientos.'),
        ('camila', 'Listo, yo reviso la parte visual 👌'),
    ]),
    (('samuel', 'daniela'), [
        ('daniela', 'Hola, vi lo del grupo de estadística. ¿Todavía hay cupo?'),
        ('samuel', 'Claro, nos vemos el martes a las 3.'),
    ]),
]

GUARDADOS = [('samuel', 'liate'), ('luciana', 'exponer'), ('camila', 'presupuesto'), ('daniela', 'git')]


class PasswordEjemploInvalida(ValueError):
    """EJEMPLO_PASSWORD no sirve para las cuentas de ejemplo."""


def correo_de(clave):
    return f'{clave}@{DOMINIO}'


def insertar_contenido_ejemplo(conn, password):
    """Carga el contenido en una base recién creada, todo o nada. Devuelve cuántas cuentas creó."""
    if len(password) < MIN_PASSWORD:
        raise PasswordEjemploInvalida(f'EJEMPLO_PASSWORD debe tener al menos {MIN_PASSWORD} caracteres.')
    with conn:
        # Explícito: migrar_db.abrir() da una conexión que confirma cada sentencia por separado.
        conn.execute('BEGIN')
        _insertar(conn, generate_password_hash(password))
    return len(USUARIOS)


def _insertar(conn, password_cifrada):
    # La base guarda las horas en UTC, como CURRENT_TIMESTAMP.
    ahora = datetime.now(timezone.utc)

    def hace(horas=0, minutos=0):
        return (ahora - timedelta(hours=horas, minutes=minutos)).strftime('%Y-%m-%d %H:%M:%S')

    def agregar(tabla, **valores):
        columnas = ', '.join(valores)
        marcas = ', '.join('?' for _ in valores)
        return conn.execute(f'INSERT INTO {tabla} ({columnas}) VALUES ({marcas})', tuple(valores.values())).lastrowid

    usuarios = {
        clave: agregar('usuarios', nombre=nombre, correo=correo_de(clave), password=password_cifrada, carrera=carrera,
                       universidad=UNIVERSIDAD, semestre=semestre, bio=bio, rol=rol, verificado=0)
        for clave, nombre, carrera, semestre, bio, rol in USUARIOS
    }
    for seguidor, seguido in SEGUIDORES:
        agregar('seguidores', seguidor_id=usuarios[seguidor], seguido_id=usuarios[seguido])

    publicaciones, horas_de = {}, {}
    for clave, autor, titulo, contenido, categoria, anonima, horas in PUBLICACIONES:
        etiquetas = extraer_hashtags(contenido)
        publicaciones[clave] = agregar(
            'publicaciones', autor_id=usuarios[autor], titulo=titulo, contenido=contenido, categoria=categoria,
            hashtags=json.dumps(etiquetas, ensure_ascii=False) if etiquetas else None,
            es_anonimo=anonima, creado_en=hace(horas))
        horas_de[clave] = horas
    comentarios = []
    for numero, (clave, autor, texto) in enumerate(COMENTARIOS):
        # Después de la publicación y en orden: ninguno queda en el futuro.
        comentarios.append(agregar(
            'comentarios', publicacion_id=publicaciones[clave], autor_id=usuarios[autor], contenido=texto,
            creado_en=hace(horas_de[clave], -(10 + 2 * numero))))
    for clave, personas in REACCIONES:
        for persona in personas:
            agregar('reacciones_publicacion', usuario_id=usuarios[persona], publicacion_id=publicaciones[clave])
    for persona, clave in GUARDADOS:
        agregar('guardados', usuario_id=usuarios[persona], publicacion_id=publicaciones[clave])

    foros = {
        nombre: agregar('foros', nombre=nombre, descripcion=descripcion, categoria=categoria,
                        creado_por=usuarios['moderacion'])
        for nombre, descripcion, categoria in FOROS
    }
    for persona, foro in SUSCRIPCIONES:
        agregar('suscripciones_foro', usuario_id=usuarios[persona], foro_id=foros[foro])
    preguntas = {}
    for clave, foro, autor, tipo, titulo, contenido, anonima, horas in PREGUNTAS:
        preguntas[clave] = agregar(
            'preguntas_foro', foro_id=foros[foro], autor_id=usuarios[autor], tipo=tipo, titulo=titulo,
            contenido=contenido, es_anonimo=anonima, creado_en=hace(horas))
        horas_de[clave] = horas
    for numero, (clave, autor, texto, aceptada, votantes) in enumerate(RESPUESTAS):
        respuesta = agregar(
            'respuestas_foro', pregunta_id=preguntas[clave], autor_id=usuarios[autor], contenido=texto,
            aceptada=aceptada, creado_en=hace(horas_de[clave], -(20 + 5 * numero)))
        for persona in votantes:
            agregar('votos_respuesta', usuario_id=usuarios[persona], respuesta_id=respuesta)

    proyectos = {}
    for clave, autor, titulo, descripcion, tecnologias, materia, estado, aplausos in PROYECTOS:
        proyectos[clave] = agregar(
            'proyectos', autor_id=usuarios[autor], titulo=titulo, descripcion=descripcion,
            tecnologias=json.dumps(tecnologias, ensure_ascii=False), materia=materia, estado=estado)
        for persona in aplausos:
            agregar('aplausos_proyecto', usuario_id=usuarios[persona], proyecto_id=proyectos[clave])
    for clave, autor, texto in COMENTARIOS_PROYECTO:
        agregar('comentarios_proyecto', proyecto_id=proyectos[clave], autor_id=usuarios[autor], contenido=texto)

    for _, creador, titulo, descripcion, categoria, dias, inicio, fin, lugar, cupos, agenda, inscritos in EVENTOS:
        evento = agregar(
            'eventos', creador_id=usuarios[creador], titulo=titulo, descripcion=descripcion, categoria=categoria,
            fecha=(ahora.date() + timedelta(days=dias)).isoformat(), hora_inicio=inicio, hora_fin=fin, lugar=lugar,
            cupos=cupos, organizador='Estudiantes de Ágora',
            agenda=json.dumps([{'hora': hora, 'item': item} for hora, item in agenda], ensure_ascii=False)
            if agenda else None)
        for persona in inscritos:
            agregar('inscripciones_evento', usuario_id=usuarios[persona], evento_id=evento)

    for participantes, textos in CONVERSACIONES:
        conversacion = agregar('conversaciones', ultimo_msg=hace(1))
        for persona in participantes:
            agregar('participantes_conversacion', conversacion_id=conversacion, usuario_id=usuarios[persona])
        for numero, (autor, texto) in enumerate(textos):
            agregar('mensajes', conversacion_id=conversacion, autor_id=usuarios[autor], contenido=texto, leido=1,
                    creado_en=hace(1, 5 * (len(textos) - 1 - numero)))

    agregar('notificaciones', usuario_id=usuarios['mateo'], tipo='comentario',
            mensaje='Samuel Herrera comentó tu publicación.', url=f"/post/{publicaciones['liate']}")
    agregar('notificaciones', usuario_id=usuarios['samuel'], tipo='respuesta_foro',
            mensaje='Mateo Salazar respondió tu pregunta en el foro.',
            url=f"/foros/{foros['Cálculo']}/pregunta/{preguntas['sustitucion']}")
    agregar('reportes', reportado_por=usuarios['samuel'], tipo='publicacion', referencia_id=publicaciones['lunes'],
            motivo='otro', descripcion='Reporte de ejemplo: no parece contenido académico.')
    agregar('reportes', reportado_por=usuarios['luciana'], tipo='comentario', referencia_id=comentarios[4],
            motivo='otro', descripcion='Reporte de ejemplo para mostrar la moderación.', estado='en_revision')
