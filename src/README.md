# Mergington High School — actividades extracurriculares Version 2026

Aplicación web sencilla para consultar las actividades extracurriculares de
Mergington High School y registrar alumnos. El backend usa **FastAPI** y la
interfaz está construida con HTML, CSS y JavaScript.

## Funcionalidades

- Consultar las actividades, sus horarios, capacidad y alumnos inscritos.
- Inscribir un correo electrónico en una actividad.
- Evitar inscripciones duplicadas y rechazar actividades completas.
- Actualizar la disponibilidad y la lista de participantes después de una
  inscripción.
- Explorar y probar la API desde la documentación interactiva de FastAPI.

## Estructura del proyecto

Ejecuta los comandos de esta guía desde la carpeta raíz del repositorio:

```text
.
├── requirements.txt       # Dependencias de la aplicación y las pruebas
├── pytest.ini             # Configuración de pytest
├── tests/
│   └── test_app.py        # Pruebas automatizadas de la API y recursos web
└── src/
    ├── app.py             # Aplicación FastAPI, datos y endpoints
    ├── README.md          # Esta guía
    └── static/
        ├── index.html     # Página principal
        ├── app.js         # Consulta de actividades e inscripción
        └── styles.css     # Estilos de la interfaz
```

## Requisitos

- Python instalado y disponible desde PowerShell como `py` o `python`.
- PowerShell.

## Instalación y ejecución en PowerShell

Abre PowerShell en la carpeta raíz del repositorio y ejecuta:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn src.app:app --reload
```

Si PowerShell impide activar el entorno virtual, permite scripts solo para la
sesión actual y vuelve a activarlo:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Con el servidor en marcha, visita:

- Aplicación web: <http://localhost:8000/>
- Documentación interactiva de la API: <http://localhost:8000/docs>
- Documentación alternativa: <http://localhost:8000/redoc>

Detén el servidor con `Ctrl+C`.

## API

| Método | Ruta | Descripción |
| --- | --- | --- |
| `GET` | `/` | Redirige a la página web. |
| `GET` | `/activities` | Devuelve las actividades, sus detalles y correos inscritos. |
| `POST` | `/activities/{activity_name}/signup?email={email}` | Inscribe al alumno y devuelve las plazas restantes. |

El endpoint de inscripción devuelve un error `404` si la actividad no existe y
un error `400` si ya está completa o el correo ya está inscrito. El parámetro
`email` es obligatorio.

### Consultar actividades desde PowerShell

```powershell
$actividades = Invoke-RestMethod -Uri "http://localhost:8000/activities"
$actividades | ConvertTo-Json -Depth 5
```

### Inscribir un alumno desde PowerShell

Codifica los espacios del nombre de la actividad y los caracteres especiales
del correo en la URL. Por ejemplo:

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri "http://localhost:8000/activities/Chess%20Club/signup?email=alumno%40ejemplo.com"
```

La respuesta incluye un mensaje de confirmación y `spots_left`, que indica los
asientos disponibles después de la inscripción.

## Ejecutar las pruebas

Con las dependencias instaladas, ejecuta desde la raíz del repositorio:

```powershell
python -m pytest -q
```

Las pruebas cubren la redirección de inicio, la entrega de la página y el
JavaScript, la consulta de actividades, las inscripciones exitosas, los
duplicados, las actividades completas o inexistentes y la ausencia del correo.

## Almacenamiento de datos

Las actividades y los participantes se almacenan actualmente en memoria en
`src/app.py`; no se usa una base de datos. Por eso, las nuevas inscripciones se
pierden al reiniciar el servidor y los datos vuelven a los valores iniciales
definidos en el código.

## Contacto y reporte de problemas

Si encuentras un error, un problema al ejecutar la aplicación o una falla en
las pruebas, escribe a [leonardo.sanchez@live.com.mx](mailto:leonardo.sanchez@live.com.mx)
para que se pueda revisar. Incluye, si es posible, los pasos para reproducir el
problema, el mensaje de error y los cambios relacionados.
