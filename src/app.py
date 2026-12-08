
"""API web para consultar actividades extracurriculares e inscribir alumnos.

La aplicación FastAPI sirve la interfaz web desde ``/static``. Sus endpoints
permiten consultar las actividades y registrar alumnos, verificando que la
actividad exista, tenga plazas disponibles y que el correo no esté ya inscrito.

Endpoints principales:
    GET /: redirige a la página principal.
    GET /activities: devuelve actividades, detalles y correos inscritos.
    POST /activities/{activity_name}/signup?email=...: registra un alumno y
        devuelve el número de plazas que quedan.

Los datos se guardan en el diccionario ``activities`` en memoria; por ello,
los cambios de inscripción se pierden cuando se reinicia el servidor.

Para iniciar el servidor desde la raíz del proyecto:
    python -m uvicorn src.app:app --reload
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os
from pathlib import Path

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

activities = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    }
}


@app.get("/")
def root():
    """Redirige la raíz del servidor a la página web estática."""
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    """Devuelve todas las actividades y sus participantes actuales."""
    return activities


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Inscribe un correo en una actividad y devuelve sus plazas restantes.

    Args:
        activity_name: Nombre de una actividad existente.
        email: Correo del alumno que solicita la inscripción.

    Raises:
        HTTPException: Con código 404 si la actividad no existe, o 400 si está
            completa o el alumno ya está inscrito.
    """
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="No se encontró la actividad")

    activity = activities[activity_name]
    if len(activity["participants"]) >= activity["max_participants"]:
        raise HTTPException(status_code=400, detail="La actividad está completa")

    if email in activity["participants"]:
        raise HTTPException(
            status_code=400,
            detail="El estudiante ya está inscrito en esta actividad",
        )

    activity["participants"].append(email)
    spots_left = activity["max_participants"] - len(activity["participants"])
    return {
        "message": f"Se inscribió a {email} en {activity_name}",
        "spots_left": spots_left,
    }
