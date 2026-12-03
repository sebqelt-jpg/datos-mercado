# Texto para la nueva tarea programada (reemplaza la actual)

Prepara el "Resumen de mercados" de hoy (a las 14:25 hora de Nueva York, antes del cierre de las 16:00).

1. NO busques precios en la web. Lee los datos desde GitHub:
   https://raw.githubusercontent.com/sebqelt-jpg/datos-mercado/main/datos.json
   Revisa `generado_utc`: si tiene más de 3 horas, avisa que los datos están atrasados. Los tickers con
   estado "sin dato" se muestran así, con su motivo; nunca estimes ni inventes cifras.
2. Con datos.json calcula/redacta: 3 titulares, contexto del día (cada punto con fuente y URL; busca solo
   noticias, no precios), "¿Comprar hoy antes del cierre?", tarjeta de BNY (precio, métricas, dividendos
   recientes de `dividendos_bny`) e ideas para investigar. Guarda esto como `contexto.json`
   (esquema en el encabezado de index.html).
3. Portafolio: léelo SOLO desde mi almacenamiento privado (archivo local o conector privado), usa Decimal
   para los cálculos y los precios de datos.json. Nunca lo escribas en el repo, ni en commits, ni en
   páginas públicas; la página con portafolio se publica únicamente como artifact privado.
4. Publica/actualiza el artifact del resumen (enlace: https://claude.ai/artifact/CMgSgSC3urcB42SXB7xE6c).
5. Cierra con el aviso: "Información general, no asesoría financiera. Las rentabilidades pasadas no aseguran las futuras."

Cómo reemplazar la actual: en Claude Code → Tareas programadas, edita (o desactiva y crea) la tarea
existente y pega este texto como prompt. Misma hora y días (lun–vie, 14:25 America/New_York).
