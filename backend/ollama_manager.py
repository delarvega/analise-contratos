import subprocess
import requests
import time
import os
import sys
import threading
from pathlib import Path

class OllamaManager:
    """
    Gerenciador de Ollama - Inicia e monitora a conexão com Ollama
    """
    
    def __init__(self):
        self.ollama_process = None
        self.ollama_url = "http://localhost:11434"
        self.api_endpoint = f"{self.ollama_url}/api/generate"
        # Padrão alterado para um modelo leve (~1 GB) que cabe com folga em PCs
        # com pouca RAM e CPU integrada. phi3:mini (2.2 GB) era pesado demais
        # para o hardware alvo e causava swap/OOM no Ollama.
        self.model_name = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:1.5b")
        self.is_ready = False
        self.ollama_available = False
        
    def is_ollama_running(self):
        """Verifica se Ollama está rodando"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=3)
            return response.status_code == 200
        except:
            return False
    
    def start_ollama(self):
        """Tenta iniciar Ollama automaticamente"""
        try:
            # Primeiro, verificar se já está rodando
            if self.is_ollama_running():
                print("[Ollama] ✅ Ollama já está em execução")
                self.ollama_available = True
                return True
            
            print("[Ollama] 🔄 Iniciando Ollama...")
            
            # Tentar encontrar Ollama instalado
            ollama_cmd = self._find_ollama_executable()
            
            if not ollama_cmd:
                print("[Ollama] ❌ Ollama não encontrado. Instale em https://ollama.ai")
                return False
            
            # Iniciar Ollama em background
            if sys.platform == "win32":
                self.ollama_process = subprocess.Popen(
                    [ollama_cmd, "serve"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
            else:
                self.ollama_process = subprocess.Popen(
                    [ollama_cmd, "serve"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    start_new_session=True
                )
            
            print("[Ollama] ⏳ Aguardando Ollama inicializar...")
            
            # Esperar pelo Ollama ficar pronto (máximo 15 segundos)
            for i in range(15):
                time.sleep(1)
                if self.is_ollama_running():
                    print("[Ollama] ✅ Ollama iniciado com sucesso!")
                    self.ollama_available = True
                    self.is_ready = True
                    return True
            
            print("[Ollama] ⏱️  Timeout ao iniciar Ollama")
            return False
            
        except Exception as e:
            print(f"[Ollama] ❌ Erro ao iniciar Ollama: {str(e)}")
            return False
    
    def _find_ollama_executable(self):
        """Encontra o executável do Ollama no sistema"""
        try:
            # No Windows
            if sys.platform == "win32":
                # Procurar em Program Files
                common_paths = [
                    Path("C:\\Program Files\\Ollama\\ollama.exe"),
                    Path("C:\\Program Files (x86)\\Ollama\\ollama.exe"),
                    Path(os.path.expanduser("~\\AppData\\Local\\Programs\\Ollama\\ollama.exe")),
                ]
                
                for path in common_paths:
                    if path.exists():
                        return str(path)
                
                # Tentar via comando "where"
                result = subprocess.run(
                    ["where", "ollama"],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    return result.stdout.strip().split('\n')[0]
            else:
                # Em Linux/Mac, usar "which"
                result = subprocess.run(
                    ["which", "ollama"],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    return result.stdout.strip()
            
            return None
            
        except Exception as e:
            print(f"[Ollama] Erro ao procurar executável: {str(e)}")
            return None
    
    def verify_model(self):
        """Verifica quais modelos estão instalados e seleciona o melhor disponível"""
        try:
            if not self.is_ollama_running():
                print(f"[Ollama] ⚠️  Ollama não está rodando. Impossível verificar modelo.")
                return False
            
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            
            if response.status_code == 200:
                models = response.json().get("models", [])
                # Pegar nomes completos (ex: phi3:mini)
                full_model_names = [m.get("name", "") for m in models]
                # Pegar nomes base (ex: phi3)
                base_model_names = [name.split(":")[0] for name in full_model_names]
                
                print(f"[Ollama] 📦 Modelos detectados: {', '.join(full_model_names) if full_model_names else 'nenhum'}")

                # Lista de prioridade: modelos LEVES primeiro (cabem em <2 GB
                # de RAM e rodam de forma aceitável em CPU). phi3/llama3 ficam
                # como fallback para máquinas com mais memória.
                modelos_preferidos = [
                    "qwen2.5-coder:1.5b",
                    "deepseek-coder:1.3b",
                    "phi3:mini",
                    "phi3",
                    "llama3",
                    "llama3:latest",
                    "mistral",
                ]
                modelo_selecionado = None
                
                # 1. Tentar encontrar match exato na lista de preferidos
                for modelo_pref in modelos_preferidos:
                    if modelo_pref in full_model_names:
                        modelo_selecionado = modelo_pref
                        break
                
                # 2. Se não achou match exato, tentar match por nome base
                if not modelo_selecionado:
                    for modelo_pref in modelos_preferidos:
                        base_pref = modelo_pref.split(":")[0]
                        if base_pref in base_model_names:
                            # Pega o primeiro que tem esse nome base
                            idx = base_model_names.index(base_pref)
                            modelo_selecionado = full_model_names[idx]
                            break
                
                # 3. Se ainda não achou, pega o primeiro da lista do Ollama
                if not modelo_selecionado and full_model_names:
                    modelo_selecionado = full_model_names[0]

                if modelo_selecionado:
                    if modelo_selecionado != self.model_name:
                        print(f"[Ollama] ✅ Alterando modelo de '{self.model_name}' para '{modelo_selecionado}'")
                        self.model_name = modelo_selecionado
                    else:
                        print(f"[Ollama] ✅ Usando modelo: '{self.model_name}'")
                    return True
                else:
                    print(f"[Ollama] ❌ Nenhum modelo de IA disponível")
                    print(f"[Ollama] 💡 Para instalar, execute: ollama pull phi3:mini")
                    return False
            
            return False
            
        except Exception as e:
            print(f"[Ollama] Erro ao verificar modelo: {str(e)}")
            return False
    
    def ensure_ready(self):
        """Garante que Ollama está pronto para usar"""
        print("[Ollama] Inicializando sistema de IA...")
        
        # Tentar iniciar
        if not self.start_ollama():
            print("[Ollama] ⚠️  AVISO: Ollama não pode ser iniciado automaticamente")
            print("[Ollama] ℹ️  Instruções:")
            print("[Ollama]   1. Visite https://ollama.ai")
            print("[Ollama]   2. Instale Ollama")
            print("[Ollama]   3. Execute: ollama pull phi3:mini")
            print("[Ollama]   4. Reinicie este aplicativo")
            self.ollama_available = False
            return
        
        # Verificar modelo
        self.verify_model()
        
        if self.ollama_available:
            print("[Ollama] ✨ Sistema de IA pronto para usar!")
        else:
            print("[Ollama] ⚠️  Sistema funcionará em modo limitado")
    
    def is_ready_now(self):
        """
        Checagem síncrona e barata para o endpoint /analisar.
        Retorna True somente se o Ollama está respondendo E há ao menos um
        modelo instalado. Usa timeout curto para nunca prender o request.
        """
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=3)
            if response.status_code != 200:
                return False
            models = response.json().get("models", [])
            return len(models) > 0
        except Exception:
            return False

    def shutdown(self):
        """Encerra o processo do Ollama se foi iniciado por nós"""
        try:
            if self.ollama_process:
                self.ollama_process.terminate()
                print("[Ollama] Processo encerrado")
        except:
            pass


# Instância global
ollama_manager = OllamaManager()
