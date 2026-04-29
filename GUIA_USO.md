# 🚀 GUIA DE USO - AnalisePro

## ✨ Seu programa está PRONTO!

O **AnalisePro** foi corrigido e agora funciona automaticamente. Siga os passos abaixo.

---

## 📋 PASSO 1: Instalar Ollama (SE NÃO TIVER)

```bash
1. Visite: https://ollama.ai
2. Baixe e instale
3. Abra um PowerShell (como Admin)
4. Execute:
   ollama pull llama3
```

**Pronto!** Você só precisa fazer isso uma vez.

---

## 🎯 PASSO 2: Executar o Programa

### Forma Mais Fácil (Recomendada)

```
1. Na pasta do projeto, clique duas vezes em:
   START_AnalisePro.bat

2. Aguarde a inicialização
3. O navegador abrirá automaticamente ✨
```

### Forma Alternativa (Terminal)

```powershell
# Abra PowerShell na pasta do projeto:
python backend/main.py
```

---

## 💻 PASSO 3: Usar o Programa

```
1. Interface abre em: http://127.0.0.1:8000
2. Clique em "Selecionar PDF"
3. Escolha um arquivo de contrato
4. Clique em "Analisar"
5. Resultado aparece na tela ✅
```

---

## 🆘 SE HOUVER PROBLEMA

### Problema: "Ollama não encontrado"

**Solução:**
```bash
# Instale Ollama em https://ollama.ai
# Depois execute:
ollama pull llama3
```

### Problema: "Porta 8000 em uso"

**Solução automática:** O script `START_AnalisePro.bat` detecta e libera automaticamente

**Solução manual:**
```powershell
taskkill /PID 2044 /F
```

### Problema: Nada acontece

**Solução:**
```bash
# Use o terminal para ver erros:
python backend/main.py
# Erros serão visíveis no console
```

---

## ✅ VERIFICAÇÃO

Tudo está funcionando se:

- ✅ O script inicia sem erros
- ✅ Ollama começa (você verá mensagens)
- ✅ Navegador abre em http://127.0.0.1:8000
- ✅ Você consegue fazer upload de PDF
- ✅ Análise retorna resultados

---

## 📝 RESUMO

| O que fazer | Comando |
|------------|---------|
| Instalar Ollama | Visite ollama.ai |
| Baixar modelo | `ollama pull llama3` |
| Executar programa | Double-click `START_AnalisePro.bat` |
| Ver erros | `python backend/main.py` |
| Testar | Envie um PDF de contrato |

---

## 💡 DICAS

- 🔄 O programa reutiliza o Ollama que já está rodando
- 🌐 Acesso apenas local (http://127.0.0.1:8000)
- 🔒 Seus PDFs não saem do seu computador
- ⚡ Primeira análise pode demorar (Ollama carregando modelo)
- 💾 Análises são calculadas em tempo real

---

## 🎉 Pronto!

Seu **AnalisePro** está funcionando!

Para dúvidas ou problemas, verifique os arquivos de documentação no projeto.

Bom uso! 🚀
