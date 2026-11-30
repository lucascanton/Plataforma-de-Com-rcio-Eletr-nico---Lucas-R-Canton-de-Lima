from collections import deque
import math
import os
import shutil

# os arquivos de dados ficam sempre na mesma pasta do programa, não importa de onde ele é executado
PASTA = os.path.dirname(os.path.abspath(__file__))
ARQUIVO = os.path.join(PASTA, "dados_sistema.txt")
ARQUIVO_ANTERIOR = os.path.join(PASTA, "dados_sistema_anterior.txt")  # cópia da versão anterior


def ler(mensagem):
    return input(mensagem).strip()  # lê o que foi digitado, sem espaços nas pontas


def ler_texto(mensagem, proibidos="|"):
    # texto obrigatório e sem os caracteres usados como separadores (devolve None se for inválido)
    texto = ler(mensagem)
    if texto == "":
        print("Esse campo não pode ficar vazio.")
        return None
    for caractere in proibidos:
        if caractere in texto:
            print("O caractere", caractere, "não é permitido nesse campo.")
            return None
    return texto


def ler_preco(mensagem):
    # aceita 50 | 50.5 | 50,50 | 1.234,56 (devolve None se for inválido)
    texto = ler(mensagem)
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    try:
        preco = float(texto)
    except ValueError:
        preco = 0
    if not math.isfinite(preco) or round(preco, 2) <= 0:
        print("Preço inválido. Digite um número maior que zero.")
        return None
    return round(preco, 2)


def ler_estoque(mensagem):
    try:
        estoque = int(ler(mensagem))
    except ValueError:
        estoque = -1
    if estoque < 0:
        print("Estoque inválido. Digite um número inteiro igual ou maior que zero.")
        return None
    return estoque


def confirmar(mensagem):
    while True:
        resposta = ler(mensagem + " (s/n): ").lower()
        if resposta == "s":
            return True
        if resposta == "n":
            return False
        print("Responda com s ou n.")


def formatar_preco(valor):  # transforma o número em dinheiro, ex: 50.5 vira R$ 50,50
    return "R$ " + f"{valor:.2f}".replace(".", ",")


# criação das estruturas vazias
arvore = {}  # categorias (árvore): cada nó é um dicionário com os filhos
catalogo = []  # lista: cada produto é [codigo, nome, preco, estoque, categoria]
pilha = []  # carrinho de compras: guarda o código de cada produto adicionado
fila = deque()  # pagamentos pendentes: [pedido, cliente, valor, codigos dos produtos]
historico = []  # lista com os pedidos já aprovados

# controle da persistência
estado = {"texto_salvo": "", "arquivo_carregado": False}

# ----------------------------------------------------------------
# funções árvore


def separar_caminho(texto):
    # tira os espaços e quebra o texto no divisor ">" para gerar o caminho
    if texto.strip() == "":
        return []
    return [parte.strip() for parte in texto.split(">")]


def pedir_caminho(mensagem):
    return separar_caminho(ler(mensagem))


def navegar(caminho):
    # desce a árvore seguindo o caminho; devolve o nó encontrado ou None se não existir
    no = arvore
    for nome in caminho:
        if nome not in no:
            return None
        no = no[nome]
    return no


def categoria_tem_produtos(caminho):
    for produto in catalogo:
        if separar_caminho(produto[4]) == caminho:
            return True
    return False


def inserir_no():
    caminho_pai = pedir_caminho("Pai (vazio para criar uma categoria principal): ")  # vazio = raiz
    pai = navegar(caminho_pai)
    if pai is None:
        print("Esse pai não existe.")
        return
    nome = ler_texto("Nome do novo nó: ", "|>")
    if nome is None:
        return
    if nome in pai:  # não sobrescreve um nó existente (isso apagaria os filhos dele)
        print("Já existe um nó com esse nome nesse nível.")
        return
    pai[nome] = {}  # adiciona o novo nó (subcategoria)
    print("Nó inserido.")


def exibir_arvore(no, nivel):
    # função recursiva: lista os nós descendo os níveis até não haver filhos
    for nome in no:
        print("    " * nivel + " - " + nome)
        exibir_arvore(no[nome], nivel + 1)


def renomear_no():
    caminho = pedir_caminho("Caminho do nó a renomear (ex: Eletronicos > Celulares): ")  # desde a raiz
    if len(caminho) == 0 or navegar(caminho) is None:
        print("Nó não encontrado.")
        return
    pai = navegar(caminho[:-1])
    antigo = caminho[-1]
    novo = ler_texto("Novo nome: ", "|>")
    if novo is None:
        return
    if novo in pai:  # evita apagar um nó "irmão" que já usa esse nome
        print("Já existe um nó com esse nome nesse nível.")
        return
    # recria o nível trocando só o nome, para manter os filhos e a ordem
    itens = list(pai.items())
    pai.clear()
    for nome, filhos in itens:
        pai[novo if nome == antigo else nome] = filhos
    # atualiza a categoria dos produtos que estavam nesse nó ou abaixo dele
    tamanho = len(caminho)
    for produto in catalogo:
        partes = separar_caminho(produto[4])
        if partes[:tamanho] == caminho:
            partes[tamanho - 1] = novo
            produto[4] = " > ".join(partes)
    print("Nó renomeado.")


def remover_no():
    caminho = pedir_caminho("Caminho do nó a remover (ex: Eletronicos > Celulares): ")
    if len(caminho) == 0 or navegar(caminho) is None:
        print("Nó não encontrado.")
        return
    if len(navegar(caminho)) > 0:  # tem filhos: não pode apagar
        print("Não é possível remover: esse nó tem filhos. Remova os filhos primeiro.")
        return
    if categoria_tem_produtos(caminho):
        print("Não é possível remover: existem produtos nessa categoria.")
        return
    pai = navegar(caminho[:-1])
    del pai[caminho[-1]]
    print("Nó removido.")


def menu_departamentos():  # menu de navegação
    while True:
        print("\n--- DEPARTAMENTOS (Árvore) ---")
        print("1-Inserir  2-Exibir  3-Renomear  4-Remover  0-Voltar")
        op = ler("Opção: ")
        if op == "1":
            inserir_no()
        elif op == "2":
            if len(arvore) == 0:
                print("Árvore vazia.")
            exibir_arvore(arvore, 0)
        elif op == "3":
            renomear_no()
        elif op == "4":
            remover_no()
        elif op == "0":
            break
        else:
            print("Opção inválida.")


# ----------------------------------------------------------------
# funções lista


def buscar_produto(codigo):
    # percorre a lista e devolve o produto com esse código (ou None). Usada por carrinho e pagamentos.
    for produto in catalogo:
        if produto[0] == codigo:
            return produto
    return None


def quantidade_na_fila(codigo):
    # unidades desse produto que já estão em pedidos aguardando aprovação
    total = 0
    for pedido in fila:
        total = total + pedido[3].count(codigo)
    return total


def quantidade_reservada(codigo):
    return pilha.count(codigo) + quantidade_na_fila(codigo)


def cadastrar_produto():
    codigo = ler_texto("Código: ", "|,")  # a vírgula separa os itens de um pedido no arquivo
    if codigo is None:
        return
    if buscar_produto(codigo) is not None:
        print("Já existe produto com esse código.")
        return
    # o produto só pode ser cadastrado em uma categoria que existe na ÁRVORE
    categoria = pedir_caminho("Categoria (ex: Eletronicos > Celulares): ")
    if len(categoria) == 0 or navegar(categoria) is None:
        print("Categoria não existe. Cadastre antes no menu Departamentos.")
        return
    nome = ler_texto("Nome: ")
    if nome is None:
        return
    preco = ler_preco("Preço: ")
    if preco is None:
        return
    estoque = ler_estoque("Estoque: ")
    if estoque is None:
        return
    catalogo.append([codigo, nome, preco, estoque, " > ".join(categoria)])  # insere no fim da lista
    print("Produto cadastrado.")


def mostrar_produto(p):
    print(p[0], "-", p[1], "-", formatar_preco(p[2]), "- estoque:", p[3], "-", p[4])


def listar_produtos():
    if len(catalogo) == 0:
        print("Catálogo vazio.")
    for p in catalogo:
        mostrar_produto(p)


def atualizar_produto():
    produto = buscar_produto(ler("Código do produto a atualizar: "))
    if produto is None:
        print("Produto não encontrado.")
        return
    # lê e valida tudo antes de alterar, para o produto não ficar atualizado pela metade
    nome = ler_texto("Novo nome: ")
    if nome is None:
        return
    preco = ler_preco("Novo preço: ")
    if preco is None:
        return
    estoque = ler_estoque("Novo estoque: ")
    if estoque is None:
        return
    reservado = quantidade_reservada(produto[0])
    if estoque < reservado:
        print("Estoque não pode ser menor que", reservado, "(unidades no carrinho ou em pedidos pendentes).")
        return
    produto[1] = nome
    produto[2] = preco
    produto[3] = estoque
    print("Produto atualizado.")


def remover_produto():
    codigo = ler("Código do produto a remover: ")
    produto = buscar_produto(codigo)
    if produto is None:
        print("Produto não encontrado.")
        return
    if codigo in pilha:
        print("Produto está no carrinho. Desfaça a ação antes de remover.")
        return
    if quantidade_na_fila(codigo) > 0:
        print("Produto está em um pedido aguardando aprovação. Aprove o pedido antes de remover.")
        return
    catalogo.remove(produto)
    print("Produto removido.")


def menu_catalogo():  # menu lista
    while True:
        print("\n--- CATÁLOGO (Lista) ---")
        print("1-Cadastrar  2-Listar  3-Atualizar  4-Remover  0-Voltar")
        op = ler("Opção: ")
        if op == "1":
            cadastrar_produto()
        elif op == "2":
            listar_produtos()
        elif op == "3":
            atualizar_produto()
        elif op == "4":
            remover_produto()
        elif op == "0":
            break
        else:
            print("Opção inválida.")


# ----------------------------------------------------------------
# funções pilha


def adicionar_ao_carrinho():
    listar_produtos()
    if len(catalogo) == 0:
        return
    codigo = ler("Código do produto a adicionar: ")
    produto = buscar_produto(codigo)  # consulta o CATÁLOGO
    if produto is None:
        print("Produto não encontrado.")
        return
    # desconta o que já está no carrinho e nos pedidos pendentes
    if quantidade_reservada(codigo) >= produto[3]:
        print("Estoque insuficiente.")
        return
    pilha.append(codigo)  # entra no TOPO (fim da lista)
    print(produto[1], "adicionado ao carrinho.")


def calcular_total():
    total = 0
    for codigo in pilha:
        produto = buscar_produto(codigo)
        if produto is not None:
            total = total + produto[2]
    return round(total, 2)


def listar_carrinho():
    if len(pilha) == 0:
        print("Carrinho vazio.")
    for codigo in reversed(pilha):  # mostra do topo para a base
        produto = buscar_produto(codigo)
        if produto is not None:
            print(produto[1], "-", formatar_preco(produto[2]))
    print("Total:", formatar_preco(calcular_total()))


def desfazer_acao():
    if len(pilha) == 0:
        print("Carrinho vazio.")
        return
    codigo = pilha.pop()  # sai do TOPO (último que entrou)
    produto = buscar_produto(codigo)
    nome = codigo if produto is None else produto[1]
    print("Desfeito:", nome, "saiu do carrinho.")


def pedido_existe(numero):
    for pedido in list(fila) + historico:
        if pedido[0] == numero:
            return True
    return False


def finalizar_compra():
    # transforma o carrinho (PILHA) em um pagamento na FILA
    if len(pilha) == 0:
        print("Carrinho vazio.")
        return
    for codigo in pilha:
        produto = buscar_produto(codigo)
        if produto is None or quantidade_reservada(codigo) > produto[3]:
            print("Estoque insuficiente para o produto", codigo + ". Revise o carrinho.")
            return
    numero = ler_texto("Número do pedido: ")
    if numero is None:
        return
    if pedido_existe(numero):
        print("Já existe um pedido com esse número.")
        return
    cliente = ler_texto("Nome do cliente: ")
    if cliente is None:
        return
    valor = calcular_total()
    itens = list(pilha)  # cópia dos códigos (para não perder ao limpar o carrinho)
    fila.append([numero, cliente, valor, itens])  # entra no FIM da fila
    pilha.clear()  # carrinho esvaziado
    print("Compra finalizada. Pagamento do pedido", numero, "aguardando aprovação.")


def menu_carrinho():
    while True:
        print("\n--- CARRINHO (Pilha) ---")
        print("1-Adicionar produto  2-Ver carrinho  3-Desfazer última ação  4-Finalizar compra  0-Voltar")
        op = ler("Opção: ")
        if op == "1":
            adicionar_ao_carrinho()
        elif op == "2":
            listar_carrinho()
        elif op == "3":
            desfazer_acao()
        elif op == "4":
            finalizar_compra()
        elif op == "0":
            break
        else:
            print("Opção inválida.")


# ----------------------------------------------------------------
# funções fila


def mostrar_pedido(p):
    print("Pedido", p[0], "-", p[1], "-", formatar_preco(p[2]), "-", len(p[3]), "item(ns)")


def listar_fila():
    if len(fila) == 0:
        print("Fila vazia.")
    for posicao, p in enumerate(fila, 1):
        print(str(posicao) + "º", end=" - ")
        mostrar_pedido(p)


def listar_historico():
    if len(historico) == 0:
        print("Nenhum pedido aprovado ainda.")
    for p in historico:
        mostrar_pedido(p)


def corrigir_cliente_do_primeiro():
    if len(fila) == 0:
        print("Fila vazia.")
        return
    cliente = ler_texto("Novo nome do cliente do primeiro pagamento: ")
    if cliente is None:
        return
    fila[0][1] = cliente  # só mexe no da frente
    print("Pagamento atualizado.")


def aprovar_pagamento():
    if len(fila) == 0:
        print("Fila vazia.")
        return
    p = fila[0]  # confere o primeiro da fila antes de retirar
    for codigo in p[3]:
        produto = buscar_produto(codigo)
        if produto is None or produto[3] < p[3].count(codigo):
            print("Pedido", p[0], "não aprovado: estoque insuficiente para o produto", codigo + ".")
            print("Atualize o estoque (ou cadastre o produto) no Catálogo e tente novamente.")
            return
    fila.popleft()  # sai do INÍCIO da fila (primeiro que entrou)
    for codigo in p[3]:  # baixa o estoque no CATÁLOGO
        produto = buscar_produto(codigo)
        produto[3] = produto[3] - 1
    historico.append(p)  # guarda o pedido aprovado no histórico
    print("Pedido", p[0], "aprovado. Estoque atualizado.")


def menu_pagamentos():
    while True:
        print("\n--- PAGAMENTOS (Fila) ---")
        print("1-Listar fila  2-Corrigir cliente do primeiro  3-Aprovar o primeiro  4-Ver pedidos aprovados  0-Voltar")
        print("(os pagamentos entram na fila ao finalizar a compra no Carrinho)")
        op = ler("Opção: ")
        if op == "1":
            listar_fila()
        elif op == "2":
            corrigir_cliente_do_primeiro()
        elif op == "3":
            aprovar_pagamento()
        elif op == "4":
            listar_historico()
        elif op == "0":
            break
        else:
            print("Opção inválida.")


# ----------------------------------------------------------------
# persistência


def listar_caminhos(no, prefixo):
    # devolve o caminho da raiz até cada folha, ex: [["Eletronicos", "Celulares"]]
    caminhos = []
    for nome in no:
        novo = prefixo + [nome]
        if len(no[nome]) == 0:  # sem filhos = folha
            caminhos.append(novo)
        else:
            caminhos = caminhos + listar_caminhos(no[nome], novo)
    return caminhos


def texto_pedido(p):
    # monta o trecho rotulado de um pedido (usado para FILA e HISTORICO)
    return ("pedido=" + p[0] + "|cliente=" + p[1] + "|valor=" + str(p[2]) +
            "|itens=" + ",".join(p[3]))


def gerar_texto():
    # monta o conteúdo completo do arquivo a partir do que está na memória
    linhas = []
    for caminho in listar_caminhos(arvore, []):
        linhas.append("ARVORE|" + "|".join(caminho))
    for p in catalogo:
        linhas.append("LISTA|codigo=" + p[0] + "|nome=" + p[1] + "|preco=" + str(p[2]) +
                      "|estoque=" + str(p[3]) + "|categoria=" + p[4])
    for codigo in pilha:  # da base para o topo
        linhas.append("PILHA|codigo=" + codigo)
    for p in fila:  # do início para o fim
        linhas.append("FILA|" + texto_pedido(p))
    for p in historico:
        linhas.append("HISTORICO|" + texto_pedido(p))
    return "".join(linha + "\n" for linha in linhas)


def ha_alteracoes():
    return gerar_texto() != estado["texto_salvo"]


def pegar_campos(campos, rotulos):
    # confere os rótulos e devolve os valores, ex: "preco=50.0" -> "50.0"
    if len(campos) != len(rotulos) + 1:
        raise ValueError("quantidade de campos incorreta")
    valores = []
    for campo, rotulo in zip(campos[1:], rotulos):
        if not campo.startswith(rotulo + "="):
            raise ValueError("campo '" + rotulo + "' não encontrado")
        valores.append(campo.split("=", 1)[1])
    return valores


def ler_numero(texto):
    numero = float(texto)
    if not math.isfinite(numero) or numero < 0:
        raise ValueError("número inválido: " + texto)
    return numero


def ler_pedido(campos):
    # reconstrói um pedido a partir dos campos da linha
    numero, cliente, valor, itens = pegar_campos(campos, ["pedido", "cliente", "valor", "itens"])
    return [numero, cliente, ler_numero(valor), itens.split(",")]


def ler_arquivo():
    # lê o arquivo para estruturas temporárias; se houver erro, a memória atual não é afetada
    dados = {"arvore": {}, "catalogo": [], "pilha": [], "fila": [], "historico": []}
    with open(ARQUIVO, "r", encoding="utf-8-sig") as arq:
        for numero_linha, linha in enumerate(arq, 1):
            campos = linha.strip().split("|")  # separa a linha em pedaços
            tipo = campos[0]  # primeiro pedaço = identificador da estrutura
            try:
                if tipo == "":
                    continue  # linha em branco
                elif tipo == "ARVORE":
                    no = dados["arvore"]
                    for nome in campos[1:]:  # cada pedaço é um nível da árvore
                        no = no.setdefault(nome, {})
                elif tipo == "LISTA":
                    codigo, nome, preco, estoque, categoria = pegar_campos(
                        campos, ["codigo", "nome", "preco", "estoque", "categoria"])
                    if any(p[0] == codigo for p in dados["catalogo"]):
                        raise ValueError("código de produto repetido")
                    if int(estoque) < 0:
                        raise ValueError("estoque negativo")
                    dados["catalogo"].append([codigo, nome, ler_numero(preco), int(estoque), categoria])
                elif tipo == "PILHA":
                    dados["pilha"].append(pegar_campos(campos, ["codigo"])[0])
                elif tipo == "FILA":
                    dados["fila"].append(ler_pedido(campos))
                elif tipo == "HISTORICO":
                    dados["historico"].append(ler_pedido(campos))
                else:
                    raise ValueError("tipo de registro desconhecido")
            except ValueError as erro:
                raise ValueError("linha " + str(numero_linha) + ": " + str(erro))
    return dados


def salvar_dados():
    # devolve True se salvou
    if os.path.exists(ARQUIVO) and not estado["arquivo_carregado"]:
        print("Salvamento cancelado: já existe um arquivo que não foi carregado.")
        print("Use a opção 6 (Carregar dados) antes, para não apagar o que está nele.")
        return False
    texto = gerar_texto()
    temporario = ARQUIVO + ".tmp"
    try:
        with open(temporario, "w", encoding="utf-8") as arq:
            arq.write(texto)
        if os.path.exists(ARQUIVO) and texto != estado["texto_salvo"]:
            shutil.copyfile(ARQUIVO, ARQUIVO_ANTERIOR)  # guarda a versão anterior
        os.replace(temporario, ARQUIVO)  # só troca o arquivo depois de gravar tudo
    except OSError as erro:
        print("Não foi possível salvar:", erro)
        return False
    estado["texto_salvo"] = texto
    estado["arquivo_carregado"] = True
    print("Dados salvos.")
    return True


def carregar_dados():
    if not os.path.exists(ARQUIVO):
        print("Arquivo não encontrado. Salve os dados primeiro.")
        return
    try:
        dados = ler_arquivo()
    except (OSError, ValueError) as erro:
        estado["arquivo_carregado"] = False  # protege o arquivo contra sobrescrita
        print("Não foi possível carregar o arquivo:", erro)
        print("Nada foi alterado. Corrija ou renomeie o arquivo", os.path.basename(ARQUIVO) + ".")
        return
    # substitui o conteúdo da memória
    arvore.clear()
    arvore.update(dados["arvore"])
    catalogo[:] = dados["catalogo"]
    pilha[:] = dados["pilha"]
    fila.clear()
    fila.extend(dados["fila"])
    historico[:] = dados["historico"]
    # corrige inconsistências que o arquivo possa ter
    for produto in catalogo:
        categoria = separar_caminho(produto[4])
        if navegar(categoria) is None:
            no = arvore
            for nome in categoria:
                no = no.setdefault(nome, {})
            print("Aviso: categoria recriada na árvore:", produto[4])
    for codigo in list(pilha):
        if buscar_produto(codigo) is None:
            pilha.remove(codigo)
            print("Aviso: produto inexistente retirado do carrinho:", codigo)
    estado["texto_salvo"] = gerar_texto()
    estado["arquivo_carregado"] = True
    print("Dados carregados.")


# ---------------- MENU PRINCIPAL ----------------
def menu_principal():
    while True:
        print("\n===== E-COMMERCE =====")
        print("1-Categorias (Árvore)")
        print("2-Catálogo (Lista)")
        print("3-Carrinho (Pilha)")
        print("4-Pagamentos (Fila)")
        print("5-Salvar dados")
        print("6-Carregar dados")
        print("0-Sair")
        op = ler("Opção: ")
        if op == "1":
            menu_departamentos()
        elif op == "2":
            menu_catalogo()
        elif op == "3":
            menu_carrinho()
        elif op == "4":
            menu_pagamentos()
        elif op == "5":
            salvar_dados()
        elif op == "6":
            if not ha_alteracoes() or confirmar("Alterações não salvas serão perdidas. Continuar?"):
                carregar_dados()
        elif op == "0":
            if ha_alteracoes() and confirmar("Há alterações não salvas. Salvar antes de sair?"):
                if not salvar_dados():
                    continue
            print("Encerrando.")
            break
        else:
            print("Opção inválida.")


def iniciar():
    # carrega o que já foi salvo, para um novo salvamento não apagar os dados anteriores
    if os.path.exists(ARQUIVO):
        carregar_dados()
    try:
        menu_principal()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma interrompido. Alterações não salvas foram descartadas.")


if __name__ == "__main__":
    iniciar()
