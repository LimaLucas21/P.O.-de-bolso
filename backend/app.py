from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from services.llm_service import break_demand_into_tasks
from services.clickup_service import create_clickup_tasks

app = FastAPI(title="P.O. Agent API")

# Configuração de CORS para permitir que o frontend HTML puro consuma a API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite qualquer origem (em prod, restrinja para o domínio correto)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class DemandRequest(BaseModel):
    demand: str

@app.post("/api/process-demand")
async def process_demand(request: DemandRequest):
    if not request.demand.strip():
        raise HTTPException(status_code=400, detail="A demanda não pode ser vazia.")

    # 1. Enviar para a IA atuar como P.O.
    po_json = break_demand_into_tasks(request.demand)
    
    if "error" in po_json:
        raise HTTPException(status_code=500, detail=f"Erro na IA: {po_json['error']}")

    # 2. Enviar JSON estruturado para o ClickUp
    clickup_result = create_clickup_tasks(po_json)
    
    if clickup_result.get("status") == "error":
        raise HTTPException(status_code=500, detail=clickup_result.get("message"))

    # 3. Retornar sucesso para o frontend com o plano estruturado
    return {
        "status": "success",
        "po_plan": po_json,
        "clickup_result": clickup_result
    }

@app.get("/")
def read_root():
    return {"message": "P.O. Agent API is running!"}

if __name__ == "__main__":
    import uvicorn
    # Executa a API na porta 8000
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
