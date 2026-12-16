#valores padrão (podem ser mudados pela opção 3 do menu)
filamentos = [
  {"nome": "PLA", "preco_kg": 100.00, "codigo": 1},
  {"nome": "PETG", "preco_kg": 70.00, "codigo": 2},
]

#valores padrão (podem ser mudados pela opção 4 do menu)
configuracoes = {
  #preço da energia elétrica em R$ por kWh
  "preco_energia": 0.90,
  #consumo da impressora 3D em kW (150 W = 0,15 kW)
  "potencia_impressora": 0.15,
  #porcentagem de lucro desejado sobre o custo da peça
  "margem_lucro": 200,
  #taxas cobradas pela Shopee (porcentagem e taxa fixa por item vendido)
  "taxa_shopee": 20,
  "taxa_fixa_shopee": 4.50,
  #valor médio embalagem por pedido (pode ser alterado na opção 4 do menu)
  "embalagem": 1.50
}

historico_precos = []

def montar_lista_filamentos():
  lista_filamentos = ""
  for filamento in filamentos:
    lista_filamentos += f"│ {filamento['codigo']:02d} - {filamento['nome'][:12]:<12} R${filamento['preco_kg']:>6.2f}/kg │\n"
  return lista_filamentos

def pedir_numero_valido(pergunta):
  numero_final = -1
  
  while numero_final < 0:
    #validação para aceitar vírgula no lugar de ponto
    texto_inicial = input(pergunta).replace(",", ".")

    #tira o primeiro ponto e testa se tem somente dígitos
    if texto_inicial.replace(".", "", 1).isdigit():
      numero_final = float(texto_inicial)
    else:
      print("Valor inválido! Digite apenas números.")
  return numero_final

def contas_preco(gramas, horas, preco_kg, taxa_porcentagem, taxa_fixa):
  #valor do filamento usado em R$
  custo_filamento = (gramas / 1000) * preco_kg
  #valor da energia consumida em R$
  custo_energia = horas * configuracoes["potencia_impressora"] * configuracoes["preco_energia"]
  #valor total do custo da peça em R$
  custo_total = custo_filamento + custo_energia + configuracoes["embalagem"]

  #o lucro é uma porcentagem do custo da peça (pode passar de 100%) e é o mesmo em qualquer canal
  margem_lucro = configuracoes["margem_lucro"]
  lucro = custo_total * margem_lucro / 100

  #pensando no preço como 100%: uma parte é a comissão da Shopee, e o resto cobre custo, taxa fixa e lucro
  porcentagem_resto = 100 - taxa_porcentagem

  #regra de três para calcular o preço de venda com base na porcentagem que sobra
  preco_venda = (custo_total + taxa_fixa + lucro) * 100 / porcentagem_resto
  
  #comissão da Shopee em R$ (porcentagem em cima do preço de venda)
  comissao = preco_venda * taxa_porcentagem / 100

  return {
    "custo_filamento": custo_filamento,
    "custo_energia": custo_energia,
    "embalagem": configuracoes["embalagem"],
    "custo_total": custo_total,
    "comissao": comissao,
    "taxa_fixa": taxa_fixa,
    "taxas_total": comissao + taxa_fixa,
    "lucro": lucro,
    "preco_venda": preco_venda
  }

def escolher_filamento():
  print(f"""
┌───────────────────────────────┐
│      LISTA DE FILAMENTOS      │
├───────────────────────────────┤
{montar_lista_filamentos()}└───────────────────────────────┘""")
  
  #verificando se código do filamento é valido
  codigo = 0
  
  while not 1 <= codigo <= len(filamentos):
    texto_input = input("Digite o código do filamento: ")
    
    if texto_input.isdigit():
      codigo = int(texto_input)
      if not 1 <= codigo <= len(filamentos):
        print("Filamento inválido!")
    else:
      print("Digite apenas números!")

  #o código 1 está na posição 0 da lista, por isso o -1
  return filamentos[codigo - 1]

def precificar_peca():
  nome_peca = input("\nDigite o nome da peça: ")
  filamento = escolher_filamento()
  gramas = pedir_numero_valido("Quantidade de filamento usado (gramas): ")
  print("Tempo de impressão (ex: para 2h30, digite 2 e depois 30)")
  horas = pedir_numero_valido("Horas: ")
  minutos = pedir_numero_valido("Minutos: ")
  tempo_total = horas + (minutos / 60)

  #verificação de onde a peça será vendida
  print("""
┌─────────────────────────┐
│  ONDE SERÁ VENDIDA?     │
│  1 - Shopee             │
│  2 - Por fora           │
└─────────────────────────┘""")
  
  canal_de_venda = ""
  
  while canal_de_venda != "1" and canal_de_venda != "2":
    canal_de_venda = input("Digite o número da opção desejada: ")
    if canal_de_venda == "1":
      nome_canal = "Shopee"
      taxa_porcentagem = configuracoes["taxa_shopee"]
      taxa_fixa = configuracoes["taxa_fixa_shopee"]
    elif canal_de_venda == "2":
      #vendendo por fora não tem taxa
      nome_canal = "Por fora"
      taxa_porcentagem = 0
      taxa_fixa = 0
    else:
      print("Opção inválida!")

  #preço do kg do filamento escolhido
  preco_kg = filamento["preco_kg"]

  resultado = contas_preco(gramas, tempo_total, preco_kg, taxa_porcentagem, taxa_fixa)

  #as taxas só aparecem se vender pela Shopee
  bloco_taxas = ""

  if canal_de_venda == "1":
    bloco_taxas = f"""│  Taxas Shopee:      R${resultado['taxas_total']:<10.2f}│
│    ├─ Comissão {taxa_porcentagem:g}%: R${resultado['comissao']:<10.2f}│
│    └─ Taxa fixa:    R${resultado['taxa_fixa']:<10.2f}│
"""

  print(f"""
┌─────────────────────────────────┐
│  Peça: {nome_peca[:24]:<24} │
│  Canal: {nome_canal:<24}│
│                                 │
│  Custo total:       R${resultado['custo_total']:<10.2f}│
│    ├─ Filamento:    R${resultado['custo_filamento']:<10.2f}│
│    ├─ Energia:      R${resultado['custo_energia']:<10.2f}│
│    └─ Embalagem:    R${resultado['embalagem']:<10.2f}│
│                                 │
{bloco_taxas}│                                 │
│  {f"Seu lucro ({configuracoes['margem_lucro']:g}%):":<19}R${resultado["lucro"]:<10.2f}│
│  PREÇO DE VENDA:    R${resultado["preco_venda"]:<10.2f}│
└─────────────────────────────────┘""")

  #inserir no histórico
  historico_precos.append({"nome": nome_peca, "canal": nome_canal, "preco_venda": resultado["preco_venda"], "lucro": resultado["lucro"]})
  
  input("\nAperte ENTER para voltar ao menu principal...")

def mostrar_historico():
  if len(historico_precos) == 0:
    print("\nNenhum cálculo realizado ainda.")
    input("\nAperte ENTER para voltar ao menu principal...")

  else:
    lista_pecas = ""

    for calculo in historico_precos:
      preco = f"R${calculo['preco_venda']:.2f}"
      lucro = f"R${calculo['lucro']:.2f}"
      lista_pecas += f"│ {calculo['nome'][:24]:<24} {calculo['canal'][:12]:<12} {preco:<10} {lucro:<7} │\n"

    print(f"""
┌──────────────────────────────────────────────────────────┐
│                  HISTÓRICO DE CÁLCULOS                   │
└──────────────────────────────────────────────────────────┘
│ Peça                     Canal        Preço      Lucro   │
├──────────────────────────────────────────────────────────┤
{lista_pecas}└──────────────────────────────────────────────────────────┘""")
    
    input("\nAperte ENTER para voltar ao menu principal...")

def gerenciar_filamentos():
  opcao_filamento = ""
  
  while opcao_filamento != "0":
    lista_filamentos = montar_lista_filamentos()

    print(f"""
┌───────────────────────────────┐
│      LISTA DE FILAMENTOS      │
└───────────────────────────────┘
{lista_filamentos}│                               │
│ 1 - Adicionar filamento       │
│ 2 - Mudar preço de filamento  │
│ 0 - Voltar                    │
└───────────────────────────────┘""")
    
    opcao_filamento = input("Digite o número da opção desejada: ")

    if opcao_filamento == "1":
      nome = input("Nome do novo filamento: ")
      preco = pedir_numero_valido("Preço do kg (em R$): ")

      filamentos.append({"nome": nome, "preco_kg": preco, "codigo": len(filamentos) + 1})
      print(f"Filamento {nome} adicionado!")
    elif opcao_filamento == "2":
      filamento = escolher_filamento()
      filamento["preco_kg"] = pedir_numero_valido(f"Novo preço do kg de {filamento['nome']} (em R$): ")
      print("\nPreço atualizado!")
    elif opcao_filamento != "0":
      print("\nOpção inválida!")

def alterar_configuracoes():
  opcao_config = ""
  
  while opcao_config != "0":
    
    print(f"""
┌─────────────────────────────────┐
│          CONFIGURAÇÕES          │
├─────────────────────────────────┤
│  1 - Energia: {f"R${configuracoes['preco_energia']:.2f}/kWh":<18}│
│  2 - Consumo: {f"{configuracoes['potencia_impressora']: .2f}kW":<18}│
│  3 - Margem de lucro: {f"{configuracoes['margem_lucro']:.0f}%":<10}│
│  4 - Taxa Shopee: {f"{configuracoes['taxa_shopee']:.0f}%":<14}│
│  5 - Taxa fixa Shopee: {f"R${configuracoes['taxa_fixa_shopee']:.2f}":<9}│
│  6 - Embalagem: {f"R${configuracoes['embalagem']:.2f}":<16}│
│  0 - Voltar                     │
└─────────────────────────────────┘""")

    opcao_config = input("Digite o código do item que deseja alterar: ")

    if opcao_config == "1":
      configuracoes["preco_energia"] = pedir_numero_valido("Novo preço da energia (em R$/kWh): ")
      print("\nPreço da energia atualizado!")
    elif opcao_config == "2":
      configuracoes["potencia_impressora"] = pedir_numero_valido("Novo consumo da impressora (em kW): ")
      print("\nConsumo da impressora atualizado!")
    elif opcao_config == "3":
      configuracoes["margem_lucro"] = pedir_numero_valido("Nova margem de lucro (% sobre o custo): ")
      print("\nMargem de lucro atualizada!")
    elif opcao_config == "4":
      nova_taxa = pedir_numero_valido("Nova taxa da Shopee (%): ")
      
      if nova_taxa < 100:
        configuracoes["taxa_shopee"] = nova_taxa
        print("\nTaxa da Shopee atualizada!")
      else:
        print("\nA taxa da Shopee precisa ficar abaixo de 100%!")
    elif opcao_config == "5":
      configuracoes["taxa_fixa_shopee"] = pedir_numero_valido("Nova taxa fixa da Shopee (R$): ")
      print("\nTaxa fixa da Shopee atualizada!")
    elif opcao_config == "6":
      configuracoes["embalagem"] = pedir_numero_valido("Novo valor da embalagem (R$): ")
      print("\nValor da embalagem atualizado!")
    elif opcao_config != "0":
      print("\nOpção inválida!")

#MENU PRINCIPAL
opcao_menuinicial = ""

while opcao_menuinicial != "5":
  print("""
╔══════════════════════════════════╗
║  CALCULADORA DE PREÇO - PEÇAS 3D ║
╚══════════════════════════════════╝
│   1 - Precificar peça            │
│   2 - Ver histórico              │
│   3 - Filamentos                 │
│   4 - Configurações              │
│   5 - Sair                       │
└──────────────────────────────────┘""")
  opcao_menuinicial = input("Digite o número da opção desejada: ")

  if opcao_menuinicial == "1":
    precificar_peca()
  elif opcao_menuinicial == "2":
    mostrar_historico()
  elif opcao_menuinicial == "3":
    gerenciar_filamentos()
  elif opcao_menuinicial == "4":
    alterar_configuracoes()
  elif opcao_menuinicial == "5":
    print("Até logo e boas vendas!")
  else:
    print("\nOPÇÃO INVÁLIDA!")