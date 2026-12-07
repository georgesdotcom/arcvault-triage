from fastapi import FastAPI
from pydantic import BaseModel

from graph import graph

app = FastAPI(title="ArcVault Intake")


class IntakeRequest(BaseModel):
    message_id: str
    source: str
    message: str


@app.post("/intake")
def intake(req: IntakeRequest):
    result = graph.invoke(
        {
            "message_id": req.message_id,
            "source": req.source,
            "message": req.message,
        }
    )
    return result["record"]