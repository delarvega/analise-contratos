# AnalisePro - Analisador Inteligente de Contratos

Uma ferramenta premium para advogados e gestores de contratos que utiliza IA local para processar documentos com total privacidade.

## ✨ Funcionalidades
- **IA Local (Ollama):** Processamento de linguagem natural sem enviar dados para a nuvem.
- **Resumo Automático:** Identificação rápida do objeto, partes e valores.
- **Detector de Cláusulas Críticas:** Alertas automáticos para multas, renovações e exclusividade.
- **Interface Premium:** Design moderno com suporte a impressão de relatórios.
- **Privacidade Total:** Nada sai do computador do cliente.

## 🚀 Como Preparar para Venda
1. **Instalação do Ollama:** O cliente deve ter o Ollama instalado (ollama.com).
2. **Modelo Sugerido:** Execute `ollama pull llama3` para baixar o modelo de inteligência.
3. **Geração do Executável:** 
   - Execute o arquivo `build_exe.bat`.
   - Isso criará um arquivo `AnalisePro.exe` na pasta `dist`.
4. **Entrega:** Você pode entregar a pasta `dist` completa ou apenas o `.exe` (que já contém os assets).

## 🛠️ Tecnologias
- **Backend:** Python + FastAPI
- **Frontend:** Vanilla JS + CSS (Glassmorphism)
- **IA:** Ollama (Llama 3)
- **PDF Engine:** PyMuPDF

---
Criado por Thiago | Projeto Analise Contratos