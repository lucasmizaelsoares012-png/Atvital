// frontend/script.js

const API_URL = 'http://127.0.0.1:5000';
const chatHistory = document.getElementById('message-history');

// Variáveis de estado global
let currentUser = null; // O usuário logado
let partnerUser = null; // O parceiro de chat (agora dinâmico)


// --- Funções Auxiliares de UI ---

function renderMessage(msg, isSent) {
    const div = document.createElement('div');
    div.className = `message ${isSent ? 'sent' : 'received'}`;
    
    div.innerHTML = `
        <span class="content">${msg.conteudo}</span>
        <span class="timestamp">${msg.hora}</span>
    `;
    
    chatHistory.appendChild(div);
    chatHistory.scrollTop = chatHistory.scrollHeight;
}

function displayChat(userName) {
    document.getElementById('login-container').classList.add('hidden');
    document.getElementById('chat-container').classList.remove('hidden');
    
    currentUser = userName;
    
    // === CORREÇÃO: Define o parceiro de chat dinamicamente ===
    if (currentUser.toLowerCase() === 'ana') {
        // Se Ana está logada, o parceiro é Lucas
        partnerUser = 'lucas';
    } else {
        // Se Lucas (ou qualquer outro) está logado, o parceiro é Ana
        partnerUser = 'ana';
    }
    // ========================================================
    
    // Atualiza as informações na tela de chat
    document.getElementById('logged-user').textContent = `Você está logado como: ${currentUser}`;
    document.getElementById('chat-title').textContent = `Conversa com ${partnerUser.toUpperCase()}`;
    
    loadMessages(); // Carrega o histórico ao entrar no chat
}


// --- Funções de Comunicação com a API (Flask) ---

async function loadMessages() {
    if (!currentUser || !partnerUser) return;
    
    // Limpa o histórico atual
    chatHistory.innerHTML = '';
    
    try {
        const response = await fetch(`${API_URL}/mensagens/${currentUser}/${partnerUser}`);
        const mensagens = await response.json();

        if (response.ok) {
            mensagens.forEach(msg => {
                const isSent = msg.remetente === currentUser;
                renderMessage(msg, isSent);
            });
        } else {
            console.error("Erro ao carregar mensagens:", mensagens.erro);
        }
    } catch (error) {
        console.error("Falha na conexão:", error);
    }
}

async function handleLogin() {
    const nomeInput = document.getElementById('login-nome').value;
    const senhaInput = document.getElementById('login-senha').value;
    const statusText = document.getElementById('login-status');

    try {
        const response = await fetch(`${API_URL}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nome: nomeInput, senha: senhaInput })
        });

        const resultado = await response.json();

        if (response.ok) {
            statusText.textContent = resultado.mensagem;
            statusText.style.color = 'green';
            
            setTimeout(() => {
                displayChat(resultado.nome);
            }, 1000);
            
        } else {
            statusText.textContent = resultado.erro || "Erro no login.";
            statusText.style.color = 'red';
        }
    } catch (error) {
        statusText.textContent = "Erro de conexão com o servidor.";
        statusText.style.color = 'red';
        console.error(error);
    }
}

async function handleSendMessage() {
    const inputElement = document.getElementById('message-input');
    const conteudo = inputElement.value.trim();

    if (!conteudo || !currentUser || !partnerUser) return;

    try {
        const response = await fetch(`${API_URL}/enviar_mensagem`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                remetente: currentUser, 
                destinatario: partnerUser, 
                conteudo: conteudo 
            })
        });

        if (response.ok) {
            inputElement.value = ''; // Limpa o input
            await loadMessages(); // Recarrega o histórico
        } else {
            const erro = await response.json();
            alert("Erro ao enviar mensagem: " + (erro.erro || 'Desconhecido'));
        }
    } catch (error) {
        alert("Falha de conexão com a API.");
        console.error(error);
    }
}