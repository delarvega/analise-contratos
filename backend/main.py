import os
import sys
import time
import webbrowser
from threading import Timer

from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request

from pdf_reader.extractor import extrair_texto
from ia.resumo import gerar_resumo
from ia.analise_clausulas import analisar_clausulas
from ollama_manager import ollama_manager

app = FastAPI(title="Analisador de Contratos")

if hasattr(sys, '_MEIPASS'):
    STATIC_DIR = os.path.join(sys._MEIPASS, "static")
    TEMPLATES_DIR = os.path.join(sys._MEIPASS, "templates")
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    STATIC_DIR = os.path.join(BASE_DIR, "frontend", "static")
    TEMPLATES_DIR = os.path.join(BASE_DIR, "frontend", "templates")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)


@app.get("/")
async def root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/health")
async def health():
    """Status leve usado pelo frontend para decidir se libera o botão Analisar."""
    ollama_running = ollama_manager.is_ollama_running()
    ready = ollama_manager.is_ready_now() if ollama_running else False
    return {
        "ollama_running": ollama_running,
        "ready": ready,
        "model_name": ollama_manager.model_name,
    }


@app.post("/analisar")
async def analisar_pdf(pdf: UploadFile = File(...)):
    # Bloqueia cedo se a IA não está disponível, em vez de esperar timeout longo.
    if not ollama_manager.is_ready_now():
        return JSONResponse(
            status_code=503,
            content={
                "erro": (
                    "Sistema de IA (Ollama) não está disponível. "
                    "Verifique se o Ollama está rodando e se há um modelo instalado "
                    "(ex.: ollama pull qwen2.5-coder:1.5b)."
                )
            },
        )

    t0 = time.time()
    conteudo = await pdf.read()

    t1 = time.time()
    texto = extrair_texto(conteudo)
    t2 = time.time()

    print(f"[Sistema] PDF recebido. Texto extraído: {len(texto)} caracteres em {t2 - t1:.1f}s.")

    if len(texto.strip()) < 10:
        print("[Sistema] ⚠️ Aviso: texto extraído muito curto. O PDF pode ser somente imagem.")

    resumo = gerar_resumo(texto)
    t3 = time.time()
    analise = analisar_clausulas(texto)
    t4 = time.time()

    print(
        f"[Sistema] Tempos: upload={t1 - t0:.1f}s, extract={t2 - t1:.1f}s, "
        f"resumo={t3 - t2:.1f}s, clausulas={t4 - t3:.1f}s, total={t4 - t0:.1f}s"
    )

    return {
        "resumo": resumo,
        "analise": analise,
    }


if __name__ == "__main__":
    import uvicorn

    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")

    # No Windows, o console pode estar em cp1252 e quebrar com emojis (\U0001f680).
    # Tentar reconfigurar para UTF-8; se falhar (PyInstaller/--windowed), engole o erro.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    print("\n" + "=" * 50)
    print("🚀 ANALISADOR DE CONTRATOS - AnalisePro")
    print("=" * 50 + "\n")

    ollama_thread = Timer(0.5, ollama_manager.ensure_ready)
    ollama_thread.daemon = True
    ollama_thread.start()

    def open_browser():
        webbrowser.open("http://127.0.0.1:8000")

    Timer(2.0, open_browser).start()

    try:
        print("\n[Servidor] Iniciando servidor FastAPI em http://127.0.0.1:8000\n")
        uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info", use_colors=False)
    except KeyboardInterrupt:
        print("\n[Servidor] Encerrando...")
        ollama_manager.shutdown()
    except Exception as e:
        print(f"\n[Servidor] Erro: {str(e)}")
        ollama_manager.shutdown()
