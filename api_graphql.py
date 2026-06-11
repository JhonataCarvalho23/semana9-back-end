from flask import Flask, request, jsonify
import graphene
 
app = Flask(__name__)
 
# Lista inicial de produtos, simulando um banco de dados
produtos = [
    {"id": 1, "nome": "Camiseta", "preco": 50.00},
    {"id": 2, "nome": "Tênis", "preco": 120.00}
]
 
# Tipo Produto no GraphQL
class Produto(graphene.ObjectType):
    id = graphene.Int()
    nome = graphene.String()
    preco = graphene.Float()
 
# Queries: usadas para consultar dados
class Query(graphene.ObjectType):
    produtos = graphene.List(Produto)
    produto = graphene.Field(Produto, id=graphene.Int(required=True))
 
    def resolve_produtos(root, info):
        return produtos
 
    def resolve_produto(root, info, id):
        return next((p for p in produtos if p['id'] == id), None)
 
# Mutation para adicionar produto
class AdicionarProduto(graphene.Mutation):
    class Arguments:
        nome = graphene.String(required=True)
        preco = graphene.Float(required=True)
 
    produto = graphene.Field(Produto)
    mensagem = graphene.String()
 
    def mutate(root, info, nome, preco):
        novo_id = max([p['id'] for p in produtos], default=0) + 1
        novo_produto = {"id": novo_id, "nome": nome, "preco": preco}
        produtos.append(novo_produto)
        return AdicionarProduto(
            produto=novo_produto,
            mensagem="Produto adicionado com sucesso!"
        )
 
# Mutation para atualizar produto
class AtualizarProduto(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)
        nome = graphene.String()
        preco = graphene.Float()
 
    produto = graphene.Field(Produto)
    mensagem = graphene.String()
 
    def mutate(root, info, id, nome=None, preco=None):
        produto = next((p for p in produtos if p['id'] == id), None)
 
        if produto is None:
            return AtualizarProduto(
                produto=None,
                mensagem="Produto não encontrado!"
            )
 
        if nome is not None:
            produto['nome'] = nome
        if preco is not None:
            produto['preco'] = preco
 
        return AtualizarProduto(
            produto=produto,
            mensagem="Produto atualizado com sucesso!"
        )
 
# Mutation para remover produto
class RemoverProduto(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)
 
    mensagem = graphene.String()
 
    def mutate(root, info, id):
        produto = next((p for p in produtos if p['id'] == id), None)
 
        if produto is None:
            return RemoverProduto(mensagem="Produto não encontrado!")
 
        produtos.remove(produto)
        return RemoverProduto(mensagem="Produto removido com sucesso!")
 
# Agrupamento das mutations
class Mutation(graphene.ObjectType):
    adicionar_produto = AdicionarProduto.Field()
    atualizar_produto = AtualizarProduto.Field()
    remover_produto = RemoverProduto.Field()
 
schema = graphene.Schema(query=Query, mutation=Mutation)
 
# Rota única para testar o GraphQL no Postman
@app.route('/graphql', methods=['POST'])
def graphql_server():
    dados = request.get_json()
    query = dados.get('query')
    resultado = schema.execute(query)
 
    resposta = {}
    if resultado.errors:
        resposta['errors'] = [str(erro) for erro in resultado.errors]
    if resultado.data:
        resposta['data'] = resultado.data
 
    return jsonify(resposta), 200
 
if __name__ == '__main__':
    app.run(debug=True)
