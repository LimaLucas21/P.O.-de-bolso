import os
import requests
from dotenv import load_dotenv

load_dotenv(override=True)

CLICKUP_API_TOKEN = os.environ.get("CLICKUP_API_TOKEN")
CLICKUP_LIST_ID = os.environ.get("CLICKUP_LIST_ID")
BASE_URL = "https://api.clickup.com/api/v2"

def create_clickup_tasks(po_json: dict) -> dict:
    """
    Recebe o JSON gerado pelo LLM e cria as tarefas no ClickUp.
    Retorna um dicionário com os resultados.
    """
    if "error" in po_json:
        return {"status": "error", "message": "JSON do P.O. contém erro, abortando ClickUp.", "details": po_json["error"]}

    if not CLICKUP_API_TOKEN or not CLICKUP_LIST_ID:
        return {"status": "error", "message": "Credenciais do ClickUp não configuradas no .env"}

    headers = {
        "Authorization": CLICKUP_API_TOKEN,
        "Content-Type": "application/json"
    }

    created_tasks = []
    
    # Podemos criar uma Task principal representando o Épico, e as tasks como subtasks
    # Mas para simplificar inicialmente, vamos criar cada "task" do JSON como uma task independente na lista,
    # e colocar o "epic_name" como uma tag, ou simplesmente criar as tasks normalmente.
    
    epic_name = po_json.get("epic_name", "Demanda")
    epic_desc = po_json.get("epic_description", "")
    tasks = po_json.get("tasks", [])

    for task in tasks:
        payload = {
            "name": f"[{epic_name}] {task.get('name')}",
            "description": f"**Épico:** {epic_desc}\n\n**Detalhes da Tarefa:**\n{task.get('description')}",
            # "status": "TO DO", # Removido para o ClickUp usar o status inicial padrão
            "priority": 3,
        }

        url = f"{BASE_URL}/list/{CLICKUP_LIST_ID}/task"
        try:
            # 1. Cria a Tarefa Principal
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            task_id = data.get("id")
            created_tasks.append({"name": data.get("name"), "url": data.get("url")})
            
            # 2. Cria as Subtarefas vinculadas ao parent (Tarefa Principal)
            subtasks = task.get("subtasks", [])
            for sub in subtasks:
                sub_payload = {
                    "name": sub.get("name"),
                    "description": sub.get("description"),
                    "parent": task_id
                }
                sub_response = requests.post(url, headers=headers, json=sub_payload)
                sub_response.raise_for_status()
                
        except requests.exceptions.RequestException as e:
            print(f"Erro ao criar task ou subtask no ClickUp: {e}")
            if e.response is not None:
                print(e.response.text)
            return {"status": "error", "message": f"Erro ao criar tarefa ou subtarefa: {task.get('name')}"}

    return {
        "status": "success",
        "message": f"{len(created_tasks)} tarefas criadas com sucesso!",
        "tasks": created_tasks
    }
