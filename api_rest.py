from flask import Flask, jsonify, request
 
app = Flask(__name__)
 
# Lista inicial de produtos, simulando um banco de dados
produtos = [
    {"id": 1, "nome": "Camiseta", "preco": 50.00},
    {"id": 2, "nome": "Tênis", "preco": 120.00}
]
 
# Rota para listar todos os produtos
@app.route('/produtos', methods=['GET'])
def listar_produtos():
    return jsonify(produtos), 200
 
# Rota para adicionar um novo produto
@app.route('/produtos', methods=['POST'])
def adicionar_produto():
    dados = request.get_json()
 
    if not dados or 'nome' not in dados or 'preco' not in dados:
        return jsonify({"erro": "Informe nome e preco do produto."}), 400
 
    novo_id = max([p['id'] for p in produtos], default=0) + 1
    novo_produto = {
        "id": novo_id,
        "nome": dados['nome'],
        "preco": dados['preco']
    }
    produtos.append(novo_produto)
    return jsonify({
        "mensagem": "Produto adicionado com sucesso!",
        "produto": novo_produto
    }), 201
 
# Rota para atualizar um produto existente
@app.route('/produtos/<int:id>', methods=['PUT'])
def atualizar_produto(id):
    produto = next((p for p in produtos if p['id'] == id), None)
 
    if produto is None:
        return jsonify({"erro": "Produto não encontrado!"}), 404
 
    dados_atualizados = request.get_json()
    produto.update(dados_atualizados)
 
    return jsonify({
        "mensagem": "Produto atualizado com sucesso!",
        "produto": produto
    }), 200
 
# Rota para remover um produto
@app.route('/produtos/<int:id>', methods=['DELETE'])
def remover_produto(id):
    produto = next((p for p in produtos if p['id'] == id), None)
 
    if produto is None:
        return jsonify({"erro": "Produto não encontrado!"}), 404
 
    produtos.remove(produto)
    return jsonify({"mensagem": "Produto removido com sucesso!"}), 200
 
if __name__ == '__main__':
    app.run(debug=True)
