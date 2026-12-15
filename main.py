from fastapi import FastAPI

app = FastAPI(title="PsyGest")


@app.get("/")
def read_root() -> dict[str, str]:
    return {"mensaje": "La API de PsyGest está funcionando"}
