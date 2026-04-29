# 📋 Análise de Problemas - AnalisePro

## 🔍 Resumo da Análise

Projeto: **Analise Contratos (AnalisePro)**  
Local: `C:\Users\Thiago Vega\Documents\Programas App\analise-contratos`  
Executável: `dist\AnalisePro.exe`  
Status: ✅ Executável existe, mas pode ter problemas silenciosos

---

## ⚠️ Possíveis Causas para o Executável Não Abrir Corretamente

### 1. **Olama Não Está Instalado ou Não Está em Execução** ⛔ CRÍTICO

**Problema:** O projeto depende do **Ollama** para IA local. Se não está instalado ou rodando, a aplicação falhará silenciosamente.

**Evidência:**
- Arquivo `backend/ia/resumo.py` tenta conectar em `http://localhost:11434/api/generate`
- README.md menciona: "O cliente deve ter o Ollama instalado"
- Status atual: **Ollama NÃO está em execução no sistema**

**Sintomas:**
- Aplicação abre e fecha silenciosamente
- Navegador abre mas recebe erro de conexão
- Função de análise não funciona

**Solução:**
```powershell
# Verificar se Ollama está instalado
ollama --version

# Se não estiver instalado:
# 1. Baixar em https://ollama.ai (ou ollama.com)
# 2. Instalar normalmente
# 3. Abrir terminal e executar:
ollama pull llama3

# Manter Ollama rodando antes de iniciar AnalisePro
```

---

### 2. **Dependências do Python Faltando no Executável**

**Problema:** O arquivo `.spec` pode estar perdendo importações críticas.

**Dependências Necessárias (do requirements.txt):**
- ✅ fastapi
- ✅ uvicorn
- ✅ pymupdf (for fitz)
- ✅ jinja2
- ✅ requests
- ✅ python-multipart
- ⚠️ pyinstaller

**Possível Solução:**
Se reconstruir o executável, adicionar hidden imports ao `.spec`:

```python
hiddenimports=['fitz', 'pymupdf', 'uvicorn', 'fastapi'],
```

---

### 3. **Arquivos de Dados (Database) Não Estão Inclusos no Executável**

**Problema:** O arquivo `database/clausulas.json` precisa estar empacotado no `.exe`.

**Verificação:**
```python
# Em analise_clausulas.py:
json_path = os.path.join(sys._MEIPASS, "database", "clausulas.json")
```

**Sintomas:**
- Erro: "Não foi possível carregar a base de dados"

**Verificação de Inclusão no .spec:**
```python
datas=[
    ('frontend/static', 'static'), 
    ('frontend/templates', 'templates'), 
    ('backend/database', 'database')  # ✓ Está configurado
],
```

**Status:** ✅ Configurado corretamente no `.spec`

---

### 4. **Problemas de Porta 8000 Já Ocupada**

**Problema:** Se a porta 8000 já está em uso, o servidor não consegue iniciar.

**Sintomas:**
- Executável não faz nada ou fecha sozinho
- Erro: "Port 8000 already in use"

**Solução:**
```powershell
# Verificar qual processo está usando a porta 8000
netstat -ano | findstr :8000

# Encerrar o processo se necessário
taskkill /PID <ProcessID> /F
```

---

### 5. **Problema de Acesso de Arquivo/Permissões**

**Problema:** O executável ou os arquivos de dados podem não ter permissões corretas.

**Possível Causa:**
- Executável em pasta protegida
- Arquivo `.json` da database corrompido ou inacessível

**Solução:**
```powershell
# Mover para pasta sem restrições (ex: Desktop ou Documents)
# Tentar executar como administrador com clique direito
# Verificar integridade do arquivo:
Test-Path "C:\Users\Thiago Vega\Documents\Programas App\analise-contratos\backend\database\clausulas.json"
```

---

### 6. **Erro de Inicialização Silenciosa (PyInstaller Windowed)**

**Problema:** Quando compilado com `--windowed`, erros Python não aparecem em console.

**Evidência em main.py:**
```python
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")
```

**Recomendação para Debug:**
1. Criar versão de teste **sem** `--windowed`
2. Executar e capturar erros reais

---

### 7. **Problema com Paths Relativos no PyInstaller**

**Verificação:** O código usa `sys._MEIPASS` para caminhos:

```python
# ✅ Correto - Detecta se está no bundle
if hasattr(sys, '_MEIPASS'):
    STATIC_DIR = os.path.join(sys._MEIPASS, "static")
else:
    STATIC_DIR = os.path.join(BASE_DIR, "frontend", "static")
```

**Status:** ✅ Implementado corretamente

---

### 8. **Possível Corrupção do Arquivo .exe**

**Problema:** O arquivo pode estar corrompido ou incompleto.

**Verificação:**
```powershell
# Ver tamanho do arquivo
Get-ChildItem "C:\Users\Thiago Vega\Documents\Programas App\analise-contratos\dist\AnalisePro.exe" | Select-Object Length

# Deveria ser > 100 MB (inclui Python e dependências)
```

---

## ✅ Checklist de Diagnóstico

- [ ] Ollama instalado? `ollama --version`
- [ ] Ollama rodando? `ollama serve` (em outro terminal)
- [ ] Modelo llama3 baixado? `ollama list`
- [ ] Porta 8000 livre? `netstat -ano | findstr :8000`
- [ ] Arquivo `clausulas.json` existe? (em `backend/database/`)
- [ ] Arquivo `.exe` é maior que 100 MB?
- [ ] Executado como admin?
- [ ] Pasta do projeto tem permissões?

---

## 🔧 Soluções Recomendadas (Em Ordem de Prioridade)

### **Ação 1: Verificar e Instalar Ollama** (CRÍTICO)
```powershell
# 1. Verificar instalação
ollama --version

# 2. Se não houver saída, instalar de https://ollama.ai

# 3. Abrir PowerShell como Admin e rodar:
ollama pull llama3
ollama serve  # Manter rodando

# 4. Em outro terminal, executar AnalisePro.exe
```

### **Ação 2: Executar a Versão sem Console para Debug**
```powershell
cd "C:\Users\Thiago Vega\Documents\Programas App\analise-contratos"

# Modificar build_exe.bat temporariamente:
# REMOVER: --windowed
# ADICIONAR: hiddenimports=['fitz', 'pymupdf', 'uvicorn', 'fastapi']

# Rebuildar:
.\build_exe.bat
```

### **Ação 3: Teste Manual em Python**
```powershell
cd "C:\Users\Thiago Vega\Documents\Programas App\analise-contratos"

# Instalar dependências
pip install -r requirements.txt

# Rodar em modo desenvolvimento (modo console)
python backend/main.py

# Acessar http://127.0.0.1:8000 no navegador
```

### **Ação 4: Verificar Integridade dos Arquivos de Dados**
```powershell
# Verificar se clausulas.json é válido
$json = Get-Content "backend/database/clausulas.json" -Raw | ConvertFrom-Json
Write-Host "JSON válido com $(($json | Measure-Object).Count) cláusulas"
```

---

## 📝 Resumo das Causas Mais Prováveis

| Prioridade | Causa | Probabilidade | Impacto |
|-----------|-------|--------------|---------|
| 🔴 Crítica | Ollama não instalado/rodando | 80% | Aplicação não funciona |
| 🟠 Alta | Hidden imports faltando | 15% | Erro silencioso |
| 🟡 Média | Database corrompida | 3% | Erro ao analisar |
| 🟡 Média | Porta 8000 ocupada | 2% | Falha ao iniciar servidor |

---

## 🚀 Comando Rápido para Diagnosticar

```powershell
# Executar isto para testes rápidos:

# 1. Verificar Ollama
try { ollama --version } catch { Write-Host "❌ Ollama não encontrado" }

# 2. Verificar porta
$port = (Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue)
if ($port) { Write-Host "❌ Porta 8000 ocupada" } else { Write-Host "✅ Porta 8000 livre" }

# 3. Verificar database
if (Test-Path "backend/database/clausulas.json") { 
    Write-Host "✅ Arquivo clausulas.json encontrado" 
} else { 
    Write-Host "❌ Arquivo clausulas.json NÃO encontrado" 
}

# 4. Verificar .exe
$exe = Get-ChildItem "dist/AnalisePro.exe"
Write-Host "✅ Executável: $($exe.Length) bytes"
```

---

**Data da Análise:** 28/04/2026  
**Versão do Projeto:** AnalisePro 1.0
