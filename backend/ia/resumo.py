import requests
import time

from ollama_manager import ollama_manager

PROMPT_MAX_CHARS = 1500
GENERATE_TIMEOUT = 120


def _pick_fallback_model(current):
    """Tenta encontrar outro modelo instalado no Ollama (caso o atual retorne 404)."""
    try:
        tags_resp = requests.get(f"{ollama_manager.ollama_url}/api/tags", timeout=3)
        if tags_resp.status_code != 200:
            return None
        available = [m.get("name") for m in tags_resp.json().get("models", []) if m.get("name")]
        for name in available:
            if name and name != current:
                return name
        return available[0] if available else None
    except Exception:
        return None


def gerar_resumo(texto):
    """
    Integra com o Ollama local para gerar um resumo do contrato.

    Estratégia:
      1. Pré-check rápido em /api/tags (timeout 3s). Se falhar, retorna erro
         imediatamente em vez de esperar o timeout longo de /api/generate.
      2. Faz UMA tentativa em /api/generate com timeout de 120s (CPU).
         Não retentamos em timeout porque o Ollama estará no mesmo estado
         lento/travado, e retentar só dobra a espera percebida pelo usuário.
      3. Em 404 (modelo não encontrado), tenta uma única vez com outro modelo
         instalado.
    """
    url = ollama_manager.api_endpoint
    model_name = ollama_manager.model_name

    # 1. Pré-check: Ollama está vivo e tem modelo?
    inicio = time.time()
    try:
        tags = requests.get(f"{ollama_manager.ollama_url}/api/tags", timeout=3)
        if tags.status_code != 200:
            return "⚠️ Erro: Ollama respondeu de forma inesperada na verificação inicial."
        modelos_disponiveis = [m.get("name") for m in tags.json().get("models", []) if m.get("name")]
        if not modelos_disponiveis:
            return ("⚠️ Nenhum modelo de IA instalado no Ollama. "
                    "Execute: ollama pull qwen2.5-coder:1.5b")
        # Se o modelo configurado não existe, troca por um disponível.
        if model_name not in modelos_disponiveis:
            print(f"[IA] ⚠️ Modelo '{model_name}' não está instalado. Trocando para '{modelos_disponiveis[0]}'.")
            model_name = modelos_disponiveis[0]
            ollama_manager.model_name = model_name
    except requests.exceptions.RequestException:
        return ("⚠️ Erro de conexão: Ollama não está rodando. "
                "Abra um terminal e execute: ollama serve")

    prompt = (
        "Faça um resumo executivo e profissional do seguinte contrato, "
        "destacando as partes, o objeto e o valor (se houver):\n\n"
        f"{texto[:PROMPT_MAX_CHARS]}"
    )

    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
    }

    print(f"[IA] 🤖 Iniciando análise com o modelo: {model_name} (timeout {GENERATE_TIMEOUT}s)")

    try:
        response = requests.post(url, json=payload, timeout=GENERATE_TIMEOUT)
    except requests.exceptions.Timeout:
        elapsed = int(time.time() - inicio)
        print(f"[IA] ⏳ Timeout após {elapsed}s")
        return ("⚠️ Timeout: a IA local demorou demais para responder. "
                "Tente um contrato menor ou um modelo mais leve "
                "(ex.: defina OLLAMA_MODEL=deepseek-coder:1.3b).")
    except requests.exceptions.ConnectionError:
        return ("⚠️ Erro de conexão: o Ollama caiu durante a análise "
                "(possivelmente por falta de memória RAM). "
                "Reinicie o Ollama e tente um modelo mais leve.")
    except Exception as exc:
        return f"⚠️ Erro inesperado: {exc}"

    if response.status_code == 200:
        elapsed = int(time.time() - inicio)
        print(f"[IA] ✅ Análise concluída em {elapsed}s")
        return response.json().get("response", "Não foi possível gerar o resumo.")

    if response.status_code == 404:
        fallback = _pick_fallback_model(model_name)
        if fallback:
            print(f"[IA] 🔄 Modelo '{model_name}' não encontrado. Tentando '{fallback}'.")
            payload["model"] = fallback
            try:
                response = requests.post(url, json=payload, timeout=GENERATE_TIMEOUT)
                if response.status_code == 200:
                    ollama_manager.model_name = fallback
                    return response.json().get("response", "Não foi possível gerar o resumo.")
            except requests.exceptions.RequestException as exc:
                return f"⚠️ Erro ao tentar modelo alternativo: {exc}"
        return f"⚠️ Erro: Modelo '{model_name}' não encontrado no Ollama."

    return f"⚠️ Erro na IA local (Status: {response.status_code})."
