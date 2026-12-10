# language: es
# Issue #154 (RNF-09, RNF-01). Pruebas: tests/test_orientacion.py
Característica: Orientación en cada pantalla

  Escenario: Título y encabezado
    Dado que abro cualquier pantalla (feed, foros, portafolio, eventos, perfil, ajustes, ayuda, notificaciones, mensajes, moderación o administración)
    Cuando miro la pestaña y el encabezado
    Entonces ambos dicen en qué sección estoy
    Y esa sección aparece resaltada en el menú lateral

  Escenario: El detalle dice qué es y de qué sección
    Dado que abro el detalle de un evento llamado "Feria"
    Cuando miro la pestaña
    Entonces dice "Feria · Eventos"
    Y arriba hay un enlace "← Volver a eventos"

  Escenario: El perfil de otra persona no resalta "Perfil"
    Dado que abro el perfil de Luis
    Cuando miro el menú lateral
    Entonces está resaltado "Explorar"
    Y la pestaña dice "Perfil de Luis · Explorar"

  Escenario: Lista vacía con salida
    Dado que una lista no tiene datos (sin notificaciones, sin conversaciones, sin eventos)
    Cuando abro la pantalla
    Entonces veo por qué está vacía y qué puedo hacer
    Y hay un botón o enlace a esa acción

  Escenario: Sin foros, el estudiante sabe quién los crea
    Dado que no hay foros y soy estudiante
    Cuando abro Foros
    Entonces leo que los abre el equipo de administración
    Y veo un enlace "Ir al feed"

  Escenario: Después de una acción
    Dado que envío un formulario (publicar, comentar, reportar o crear un evento)
    Cuando termina
    Entonces veo un aviso con el resultado
    Y quedo en un lugar desde donde puedo seguir

  Escenario: Después de comentar
    Dado que escribo un comentario en una publicación
    Cuando lo envío
    Entonces veo el aviso "Comentario publicado."
    Y quedo en la sección de comentarios de esa publicación
