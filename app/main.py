from fastapi import FastAPI

app = FastAPI(
    title="Sistema de Gestión de Turnos",
    description="API REST para la administración y reserva de turnos.",
    version="1.0.0",
)


@app.get("/", tags=["General"])
def root():
    return {
        "mensaje": "Sistema de Gestión de Turnos",
        "version": "1.0.0",
    }