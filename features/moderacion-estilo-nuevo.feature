# language: es
Característica: Moderación y Ayuda
  Como moderador o administrador
  Quiero que el panel, los reportes y la ayuda se vean igual que el resto de Ágora
  Para trabajar con la misma claridad que tienen los estudiantes

  # Referencia: Issue #248, RNF-01, RNF-10, #241 (marco y componentes) y #141.

  Escenario: Mismo marco
    Dado que abro el panel, usuarios, foros, estadísticas, soporte, moderación, reportes, mis reportes, un formulario de reportar o Ayuda
    Entonces el contenido usa el marco de página y el título tiene 26 px
    Y las tarjetas tienen 16 px de radio y no hay texto menor a 12 px

  Escenario: Estados de un reporte
    Dado que veo un reporte en revisión, resuelto o descartado
    Entonces el estado se reconoce por su texto, no solo por su color

  Escenario: Tablas en el celular
    Dado que abro usuarios o foros con menos de 640 px de ancho
    Entonces cada fila sigue viéndose como tarjeta (#141)
