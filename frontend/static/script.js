document.addEventListener('DOMContentLoaded', () => {
    const uploadForm = document.getElementById('uploadForm');
    const pdfInput = document.getElementById('pdfInput');
    const fileNameDisplay = document.getElementById('fileName');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const loadingDiv = document.getElementById('loading');
    const loadingMessage = document.getElementById('loadingMessage');
    const loadingTimer = document.getElementById('loadingTimer');
    const cancelBtn = document.getElementById('cancelBtn');
    const resultsDiv = document.getElementById('results');
    const resumoContent = document.getElementById('resumoContent');
    const alertasContent = document.getElementById('alertasContent');
    const healthWarning = document.getElementById('healthWarning');
    const healthWarningMessage = document.getElementById('healthWarningMessage');
    const healthRetryBtn = document.getElementById('healthRetryBtn');

    // Timeout client-side: 180s. O backend tem timeout de 120s para a IA;
    // 60s extras dão margem para extração de PDF + transporte.
    const ANALYZE_TIMEOUT_MS = 180000;

    let timerInterval = null;
    let currentController = null;

    async function checkHealth() {
        try {
            const response = await fetch('/health', { method: 'GET' });
            if (!response.ok) return { ollama_running: false, ready: false };
            return await response.json();
        } catch (_) {
            return { ollama_running: false, ready: false };
        }
    }

    async function refreshHealthBanner() {
        const health = await checkHealth();
        if (!health.ready) {
            healthWarning.classList.remove('hidden');
            uploadForm.classList.add('disabled');
            analyzeBtn.disabled = true;
            if (!health.ollama_running) {
                healthWarningMessage.innerHTML =
                    'O Ollama não está rodando. Abra um terminal e execute ' +
                    '<code>ollama serve</code>, depois clique em "Tentar novamente".';
            } else {
                healthWarningMessage.innerHTML =
                    'O Ollama está rodando, mas não há modelo de IA instalado. ' +
                    'Execute <code>ollama pull qwen2.5-coder:1.5b</code> e clique em "Tentar novamente".';
            }
            return false;
        }
        healthWarning.classList.add('hidden');
        uploadForm.classList.remove('disabled');
        if (pdfInput.files.length === 0) {
            analyzeBtn.disabled = true;
        } else {
            analyzeBtn.disabled = false;
        }
        return true;
    }

    function startTimer() {
        let seconds = 0;
        loadingTimer.textContent = '0';
        timerInterval = setInterval(() => {
            seconds += 1;
            loadingTimer.textContent = String(seconds);
            if (seconds === 5) {
                loadingMessage.textContent = 'Extraindo texto do PDF...';
            } else if (seconds === 10) {
                loadingMessage.textContent =
                    'Analisando com IA (pode levar até 2 min em CPU)...';
            } else if (seconds === 60) {
                loadingMessage.textContent =
                    'IA ainda processando... (CPU lenta — aguarde ou cancele)';
            }
        }, 1000);
    }

    function stopTimer() {
        if (timerInterval) {
            clearInterval(timerInterval);
            timerInterval = null;
        }
    }

    function resetUI() {
        stopTimer();
        loadingDiv.classList.add('hidden');
        uploadForm.classList.remove('hidden');
        loadingMessage.textContent = 'Processando contrato com IA...';
        currentController = null;
    }

    pdfInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            fileNameDisplay.textContent = e.target.files[0].name;
            analyzeBtn.disabled = false;
        } else {
            fileNameDisplay.textContent = 'Escolher Arquivo PDF';
            analyzeBtn.disabled = true;
        }
    });

    healthRetryBtn.addEventListener('click', refreshHealthBanner);

    cancelBtn.addEventListener('click', () => {
        if (currentController) {
            currentController.abort();
        }
    });

    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const file = pdfInput.files[0];
        if (!file) return;

        const ready = await refreshHealthBanner();
        if (!ready) return;

        uploadForm.classList.add('hidden');
        loadingDiv.classList.remove('hidden');
        resultsDiv.classList.add('hidden');
        loadingMessage.textContent = 'Enviando PDF para o servidor...';
        startTimer();

        currentController = new AbortController();
        const timeoutId = setTimeout(() => currentController.abort('timeout'), ANALYZE_TIMEOUT_MS);

        const formData = new FormData();
        formData.append('pdf', file);

        try {
            const response = await fetch('/analisar', {
                method: 'POST',
                body: formData,
                signal: currentController.signal,
            });

            clearTimeout(timeoutId);

            if (response.status === 503) {
                const data = await response.json().catch(() => ({}));
                resetUI();
                alert(data.erro || 'Sistema de IA indisponível.');
                refreshHealthBanner();
                return;
            }

            if (!response.ok) {
                throw new Error(`Erro ao processar (HTTP ${response.status}).`);
            }

            const data = await response.json();
            stopTimer();
            loadingDiv.classList.add('hidden');
            renderResults(data);
        } catch (error) {
            clearTimeout(timeoutId);
            resetUI();
            if (error && (error.name === 'AbortError' || error === 'timeout')) {
                const seconds = Math.floor(ANALYZE_TIMEOUT_MS / 1000);
                alert(
                    `A análise foi cancelada (limite de ${seconds}s atingido ou cancelado pelo usuário).\n\n` +
                    'Dicas:\n' +
                    '- Use um modelo mais leve (ex.: deepseek-coder:1.3b).\n' +
                    '- Verifique se há RAM livre suficiente.\n' +
                    '- Tente um PDF menor.'
                );
            } else {
                alert('Erro: ' + (error.message || error));
            }
        }
    });

    function renderResults(data) {
        resultsDiv.classList.remove('hidden');
        resumoContent.textContent = data.resumo;

        alertasContent.innerHTML = '';
        if (data.analise && data.analise.length > 0) {
            data.analise.forEach((item) => {
                const div = document.createElement('div');
                div.className = 'alerta-item';
                div.innerHTML = `
                    <strong>${item.termo}</strong>
                    <p>${item.descricao}</p>
                `;
                alertasContent.appendChild(div);
            });
        } else {
            alertasContent.innerHTML =
                '<p style="color: #4ade80;"><i class="fas fa-check-circle"></i> ' +
                'Nenhuma cláusula crítica identificada automaticamente.</p>';
        }
    }

    refreshHealthBanner();
});
