from flask import Flask, jsonify, request
from flask_cors import CORS 
# Importa os gerenciadores que contêm a lógica de negócio
from servicos.gerenciador_usuarios import GerenciadorUsuarios
from servicos.gerenciador_chat import GerenciadorChat

app = Flask(__name__)
# Habilita o CORS para permitir requisições do Live Server (frontend) para este backend
CORS(app) 

# Inicializa os gerenciadores e usuários de teste
ger_usuarios = GerenciadorUsuarios()
ger_chat = GerenciadorChat()

# Cadastra usuários de teste (apenas na inicialização)
ger_usuarios.cadastrar_usuario("lucas", "123")
ger_usuarios.cadastrar_usuario("ana", "abc")

# Envia algumas mensagens iniciais para que o chat não comece vazio
usuario1 = ger_usuarios.buscar_usuario("lucas")
usuario2 = ger_usuarios.buscar_usuario("ana")
if usuario1 and usuario2:
    ger_chat.enviar_mensagem(usuario1, usuario2, "Oi Ana, tudo bem?")
    ger_chat.enviar_mensagem(usuario2, usuario1, "Tudo sim e você?")


# --- ROTAS DA API ---

@app.route('/cadastrar', methods=['POST'])
def cadastrar():
    """Cria um novo usuário e o armazena no GerenciadorUsuarios."""
    data = request.get_json()
    nome = data.get('nome')
    senha = data.get('senha')
    
    # Verifica se o usuário já existe
    if ger_usuarios.buscar_usuario(nome):
        return jsonify({"erro": f"O usuário '{nome}' já existe."}), 409 # Conflict

    # Cadastra o novo usuário usando a lógica do gerenciador
    novo_usuario = ger_usuarios.cadastrar_usuario(nome, senha)
    
    if novo_usuario:
        return jsonify({"mensagem": f"Usuário '{nome}' cadastrado com sucesso!"}), 201 # Created
    
    return jsonify({"erro": "Erro desconhecido ao cadastrar."}), 500


@app.route('/login', methods=['POST'])
def login():
    """Valida as credenciais do usuário."""
    data = request.get_json()
    nome = data.get('nome')
    senha = data.get('senha')

    usuario = ger_usuarios.validar_login(nome, senha)
    
    if usuario:
        # Retorna o nome do usuário para que o frontend saiba quem está logado
        return jsonify({"mensagem": f"Bem-vindo(a), {usuario.nome}!", "nome": usuario.nome}), 200
    else:
        return jsonify({"erro": "Nome de usuário ou senha incorretos."}), 401


@app.route('/enviar_mensagem', methods=['POST'])
def enviar_mensagem():
    """Recebe uma nova mensagem e a armazena no GerenciadorChat."""
    data = request.get_json()
    remetente_nome = data.get('remetente')
    destinatario_nome = data.get('destinatario')
    conteudo = data.get('conteudo')

    remetente = ger_usuarios.buscar_usuario(remetente_nome)
    destinatario = ger_usuarios.buscar_usuario(destinatario_nome)

    if not remetente or not destinatario:
        return jsonify({"erro": "Remetente ou destinatário não encontrado."}), 404

    ger_chat.enviar_mensagem(remetente, destinatario, conteudo)
    
    return jsonify({"mensagem": "Mensagem enviada com sucesso!"}), 200


@app.route('/mensagens/<usuario1>/<usuario2>', methods=['GET'])
def listar_mensagens(usuario1, usuario2):
    """Retorna o histórico de mensagens entre dois usuários."""
    user1 = ger_usuarios.buscar_usuario(usuario1)
    user2 = ger_usuarios.buscar_usuario(usuario2)
    
    if not user1 or not user2:
        return jsonify({"erro": "Um ou ambos usuários não encontrados."}), 404

    mensagens = ger_chat.listar_mensagens(user1, user2)
    
    # Formata as mensagens para um formato JSON que o JavaScript entenda
    mensagens_json = []
    for msg in mensagens:
        mensagens_json.append({
            "remetente": msg.remetente.nome,
            "destinatario": msg.destinatario.nome,
            "conteudo": msg.conteudo,
            "hora": msg.data_envio.strftime("%H:%M") # Hora formatada
        })

    return jsonify(mensagens_json), 200


if __name__ == '__main__':
    print("--- Servidor Flask Iniciado ---")
    app.run(debug=True)