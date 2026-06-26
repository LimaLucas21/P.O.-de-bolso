import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv(override=True)

# Initialize Groq client
client = Groq(
    api_key=os.environ.get("GROQ_API_KEY"),
)

def break_demand_into_tasks(demand: str) -> dict:
    """
    Usa o Llama (via Groq) para atuar como P.O. e quebrar a demanda em tarefas estruturadas.
    Retorna um dicionário JSON parseado.
    """
    
    prompt = f"""Você é um Product Owner (P.O.) Sênior e um Engenheiro de Software extremamente experiente.
O usuário vai te passar uma demanda bruta. O seu objetivo é analisar essa demanda de forma estratégica e dividi-la em um Épico, Tarefas (Tasks) e Subtarefas (Subtasks) de desenvolvimento acionáveis.

A demanda é:
"{demand}"

Retorne EXATAMENTE um objeto JSON válido (sem markdown, sem texto extra) com a seguinte estrutura:
{{
  "epic_name": "Nome resumido do Épico ou Funcionalidade (max 5 palavras)",
  "epic_description": "Descrição detalhada do que será construído, visão de negócio e valor entregue",
  "tasks": [
    {{
      "name": "Nome da tarefa (ex: API de Login)",
      "description": "História de usuário, regras de negócio e critérios de aceite bem definidos.",
      "subtasks": [
        {{
          "name": "Nome da subtarefa (ex: Criar tabela no banco)",
          "description": "Descrição técnica e direta do que o desenvolvedor precisa codificar."
        }}
      ]
    }}
  ]
}}

Certifique-se de que a saída seja um JSON 100% válido que possa ser lido pelo Python via json.loads().
"""

    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            # Usando Llama 3 70b ou 8b
            model="llama-3.3-70b-versatile",
            temperature=0.3, # Temperatura baixa para garantir estrutura JSON consistente
            response_format={"type": "json_object"},
        )
        
        response_text = chat_completion.choices[0].message.content
        return json.loads(response_text)
        
    except Exception as e:
        print(f"Erro ao consultar LLM: {e}")
        return {"error": str(e)}

if __name__ == "__main__":
    # Teste rápido
    test_demand = "Preciso de uma página de login com email e senha e integração com o backend."
    print("Testando P.O. agent...")
    res = break_demand_into_tasks(test_demand)
    print(json.dumps(res, indent=2, ensure_ascii=False))
