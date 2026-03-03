"""
CLI para interação com o usuário.
Permite fazer perguntas via linha de comando e receber respostas baseadas no conteúdo do PDF.
"""

import os
import warnings

# Suprime avisos conhecidos do LangChain (Pydantic V1 + Python 3.14, PGVector deprecation)
warnings.filterwarnings("ignore", message=".*Pydantic V1.*", category=UserWarning)
warnings.filterwarnings("ignore", message=".*pending deprecation.*")
warnings.filterwarnings("ignore", module="langchain_core._api.deprecation")

from dotenv import load_dotenv

from src.search import search

load_dotenv()

# Modelos de LLM por provedor (para responder ao usuário)
OPENAI_LLM_MODEL = "gpt-5-nano"
GEMINI_LLM_MODEL = "gemini-2.5-flash-lite"


def _get_llm():
    """Retorna o LLM conforme variáveis de ambiente (OpenAI ou Gemini)."""
    if os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=OPENAI_LLM_MODEL)
    if os.getenv("GOOGLE_API_KEY"):
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model=GEMINI_LLM_MODEL)
    raise ValueError(
        "Defina OPENAI_API_KEY ou GOOGLE_API_KEY no arquivo .env"
    )


QA_PROMPT = """CONTEXTO:
{contexto}

REGRAS:
- Responda somente com base no CONTEXTO.
- Se a informação não estiver explicitamente no CONTEXTO, responda:
  "Não tenho informações necessárias para responder sua pergunta."
- Nunca invente ou use conhecimento externo.
- Nunca produza opiniões ou interpretações além do que está escrito.

EXEMPLOS DE PERGUNTAS FORA DO CONTEXTO:
Pergunta: "Qual é a capital da França?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Quantos clientes temos em 2024?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Você acha isso bom ou ruim?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

PERGUNTA DO USUÁRIO:
{pergunta}

RESPONDA A "PERGUNTA DO USUÁRIO"
"""


def _build_qa_prompt(contexto: str, pergunta: str) -> str:
    """Monta o prompt de QA com contexto e pergunta do usuário."""
    return QA_PROMPT.format(contexto=contexto, pergunta=pergunta)


def main():
    print("Faça sua pergunta (ou digite 'sair' para encerrar):\n")
    llm = _get_llm()

    while True:
        pergunta = input("PERGUNTA: ").strip()
        if not pergunta or pergunta.lower() == "sair":
            break

        # Buscar os 10 trechos mais relevantes no banco vetorial
        resultados = search(pergunta, k=10)
        # Concatenar o conteúdo dos documentos no contexto
        contexto = "\n\n".join(doc.page_content for doc, _ in resultados)

        # Montar o prompt e chamar a LLM
        prompt = _build_qa_prompt(contexto=contexto, pergunta=pergunta)
        resposta_msg = llm.invoke(prompt)
        resposta = resposta_msg.content if hasattr(resposta_msg, "content") else str(resposta_msg)

        print(f"RESPOSTA: {resposta}\n")
        print("---\n")


if __name__ == "__main__":
    main()
