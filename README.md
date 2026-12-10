## Resumen de cambios
- Corrección de sintaxis en `compose.yaml` y nombre de variable `DB_HOST` para conectar `api` con `db`.
- Configuración de redes aisladas (`frontal` y `datos`) y servicio `web` (`nginx:alpine`) exponiendo únicamente `127.0.0.1:8080:80`.
- Montaje de `./nginx/default.conf` en modo solo lectura (`:ro`) y conservación del volumen nombrado `libros`.
- Documentación de arranque, prueba y parada en `README.md`.

---

## Evidencia 1: Diagnóstico y recuperación de la API
- **Síntoma:** Al realizar peticiones HTTP a la API para consultar o guardar libros, la aplicación devolvía error interno por no poder resolver el host de PostgreSQL (además de un error inicial de YAML por indentación en el volumen de `db`).
- **Línea del log / error:** `KeyError: 'DB_HOST'` (junto con `service "api" refers to undefined network datos` antes de ajustar la indentación del volumen en `compose.yaml`).
- **Causa:** En `compose.yaml` la variable de entorno estaba escrita como `DB_HOTS: db` en lugar de `DB_HOST: db` (que es la variable que lee `app.py`), y la línea `- libros:/var/lib/postgresql/data` carecía de sangría.
- **Cambio realizado:** Se corrigió la indentación del volumen en `db` y se renombró `DB_HOTS: db` a `DB_HOST: db` en el servicio `api`.
- **Prueba de recuperación:** Tras `docker compose up -d`, la petición `POST` a `/libros` devolvió código HTTP `200` y la consulta a `/` mostró `<li>Prueba — Equipo</li>` en el HTML.

---

## Evidencia 2: Persistencia tras recrear contenedores
- **Antes de recrear:** Con el libro `Prueba — Equipo` guardado en la base de datos a través de `http://127.0.0.1:8080`, se ejecutó `docker compose down` eliminando los contenedores y redes.
- **Después de recrear:** Tras ejecutar `docker compose up -d` y recargar `http://127.0.0.1:8080`, el listado volvió a mostrar `Prueba — Equipo` intacto gracias al volumen nombrado `libros` montado en `/var/lib/postgresql/data`.

---

## Respuestas a las preguntas de control

1. **Diferencia entre síntoma y causa, y uso de `localhost`:**
El síntoma es el fallo visible  el error 500 de la API o la excepción de conexión en los logs, mientras que la causa es el origen técnico en el código; DB_HOTS mal escrito en compose.yaml.  localhost funciona dentro del contenedor api porque apunta a su propia interfaz interna (127.0.0.1:8000 donde escucha Flask), pero no localiza a PostgreSQL porque db es un contenedor independiente. En nuestro entorno lo confirmamos al ver en logs que Flask escuchaba en 127.0.0.1:8000 y solo respondía con éxito al ejecutar urllib dentro de api tras corregir DB_HOST: db.

2. **Publicación de puertos, volumen nombrado y bind mount:**
 Publicamos solo el puerto de web  porque Nginx actúa como único punto de entrada que redirige hacia la api, manteniendo a la BD aislada en la red interna por seguridad. El volumen guarda de forma persistente los datos de la BD-→ /var/lib/postgresql/data.Mientras que el bind mount (./nginx/default.conf:/etc/nginx/conf.d/default.conf:ro) inyecta nuestra configuración local del servidor web en modo solo lectura sin tener que reconstruir la imagen. 
En nuestro entorno lo verificamos con docker compose ps, comprobando que únicamente biblioteca-express-web-1 expone 127.0.0.1:8080->80/tcp mientras biblioteca-express-db-1 solo tiene abierto 5432/tcp a nivel interno.
