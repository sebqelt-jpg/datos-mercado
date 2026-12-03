# Prompt para otra sesión de Claude (autónoma)

Requisito previo (lo haces tú): crear `sebqelt-jpg/datos-mercado` PÚBLICO y vacío en https://github.com/new,
instalar la app Claude GitHub en él, e iniciar la sesión nueva con ESE repo seleccionado (y `claudio_codigo` como fuente del código).

Prompt:
> Trabaja en español y de forma autónoma. Copia al repo `sebqelt-jpg/datos-mercado` el contenido de la rama
> `claude/modest-ride-xtgat0` de `sebqelt-jpg/claudio_codigo` (fetch.py, tickers.json, tests/, index.html, portafolio.py,
> requirements.txt, .gitignore, .github/workflows/datos.yml, datos.json). Nunca subas portafolio.json,
> portafolio_privado.json ni datos personales. Haz push a main. Lanza el workflow "Actualizar datos de mercado"
> con workflow_dispatch (`gh api -X POST repos/sebqelt-jpg/datos-mercado/actions/workflows/datos.yml/dispatches -f ref=main`),
> revisa el log y corrige hasta que quede en verde y datos.json se actualice. Si Yahoo bloquea a GitHub, busca una
> alternativa gratuita; si requiere clave, pídemela y guárdala como secret. Verifica que
> https://raw.githubusercontent.com/sebqelt-jpg/datos-mercado/main/datos.json responda. Informa un resumen corto.
