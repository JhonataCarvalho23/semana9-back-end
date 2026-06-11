from flask import Flask, jsonify, request, make_response
import jwt
import datetime
from functools import wraps
 
app = Flask(__name__)
 
# Chave secreta usada para assinar e validar o token JWT
app.config['SECRET_KEY'] = 'minha_chave_secreta'
 
produtos = [
    {"id": 1, "nome": "Camiseta", "preco": 50.00},
    {"id": 2, "nome": "Tênis", "preco": 120.00}
]
 
# Decorador para verificar se o token foi enviado e se é válido
def token_requerido(f):
    @wraps(f)
    def decorator(*args, **kwargs):
        token = request.headers.get('x-access-token')
 
        if not token:
            return jsonify({'mensagem': 'Token de acesso é necessário!'}), 401
 
        try:
            dados = jwt.decode(
                token,
                app.config['SECRET_KEY'],
                algorithms=["HS256"]
            )
            request.user_data = dados
        except jwt.ExpiredSignatureError:
            return jsonify({'mensagem': 'Token expirado!'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'mensagem': 'Token inválido!'}), 401
 
        return f(*args, **kwargs)
    return decorator
 
# Rota de login para gerar o token JWT
@app.route('/login', methods=['POST'])
def login():
    dados = request.get_json()
 
    if not dados or 'usuario' not in dados or 'senha' not in dados:
        return make_response('Informe usuário e senha!', 400)
 
    if dados['usuario'] == 'admin' and dados['senha'] == '1234':
        token = jwt.encode({
            'usuario': dados['usuario'],
            'perfil': 'admin',
            'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=30)
        }, app.config['SECRET_KEY'], algorithm="HS256")
 
        return jsonify({'token': token}), 200
 
    return make_response('Usuário ou senha incorretos!', 401)
 
# Rota protegida: só acessa se enviar token válido
@app.route('/produtos', methods=['GET'])
@token_requerido
def listar_produtos():
    return jsonify(produtos), 200
 
# Rota protegida: apenas administrador pode adicionar produto
@app.route('/produtos', methods=['POST'])
@token_requerido
def adicionar_produto():
    if request.user_data['perfil'] != 'admin':
        return jsonify({'mensagem': 'Ação não permitida!'}), 403
 
    dados = request.get_json()
 
    if not dados or 'nome' not in dados or 'preco' not in dados:
        return jsonify({'erro': 'Informe nome e preco do produto.'}), 400
 
    novo_id = max([p['id'] for p in produtos], default=0) + 1
    novo_produto = {
        "id": novo_id,
        "nome": dados['nome'],
        "preco": dados['preco']
    }
    produtos.append(novo_produto)
 
    return jsonify({
        'mensagem': 'Produto adicionado com sucesso!',
        'produto': novo_produto
    }), 201
 
# Rota protegida: apenas administrador pode atualizar produto
@app.route('/produtos/<int:id>', methods=['PUT'])
@token_requerido
def atualizar_produto(id):
    if request.user_data['perfil'] != 'admin':
        return jsonify({'mensagem': 'Ação não permitida!'}), 403
 
    produto = next((p for p in produtos if p['id'] == id), None)
 
    if produto is None:
        return jsonify({'erro': 'Produto não encontrado!'}), 404
 
    dados = request.get_json()
    produto.update(dados)
 
    return jsonify({
        'mensagem': 'Produto atualizado com sucesso!',
        'produto': produto
    }), 200
 
# Rota protegida: apenas administrador pode remover produto
@app.route('/produtos/<int:id>', methods=['DELETE'])
@token_requerido
def remover_produto(id):
    if request.user_data['perfil'] != 'admin':
        return jsonify({'mensagem': 'Ação não permitida!'}), 403
 
    produto = next((p for p in produtos if p['id'] == id), None)
 
    if produto is None:
        return jsonify({'erro': 'Produto não encontrado!'}), 404
 
    produtos.remove(produto)
 
    return jsonify({'mensagem': 'Produto removido com sucesso!'}), 200
 
if __name__ == '__main__':
    app.run(debug=True)
