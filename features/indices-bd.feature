# language: es
Característica: Índices de la base de datos
  Como equipo de desarrollo
  Necesito índices en las columnas que más se consultan
  Para que el feed, las notificaciones y los mensajes respondan rápido con más datos

  # Referencia: Issue #105 y RNF-04 (relacionado: #104, #126).
  # Pruebas automáticas: tests/test_indices.py
  # Una base ya creada no recibe los índices sola: se aplican con la migración
  # scripts/migraciones/002_indices.sql ("python scripts/migrar_db.py"). Una base nueva los trae en esquema.sql.

  Escenario: Los índices existen
    Dado que creo la base con scripts/esquema.sql
    Cuando consulto los índices de la base
    Entonces existen índices sobre publicaciones, comentarios, notificaciones, mensajes, reportes y eventos
    Y también sobre las reacciones, las preguntas y las respuestas de los foros

  Escenario: El feed usa un índice
    Dado que hay publicaciones en la base
    Cuando reviso el plan de la consulta del feed
    Entonces la consulta usa un índice y no recorre toda la tabla
    Y no necesita ordenar aparte

  Escenario: Una base ya creada recibe los índices
    Dado que existe una base creada antes, con datos
    Cuando ejecuto "python scripts/migrar_db.py"
    Entonces se aplica la migración "002_indices.sql"
    Y los datos anteriores siguen ahí
    Y los índices quedan iguales a los de una base nueva

  Escenario: Aplicar la migración dos veces
    Dado que la migración ya se aplicó
    Cuando ejecuto el comando otra vez
    Entonces veo "La base de datos ya está al día."
