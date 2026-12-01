import unicodedata
from pathlib import Path

import pandas as pd


PASTA_DADOS = Path(__file__).resolve().parent / "dados" / "cosmetics"
ARQUIVO_REGRAS = PASTA_DADOS / "regras_apriori.csv"
ARQUIVO_CATALOGO = PASTA_DADOS / "catalogo_cosmeticos.csv"


PRODUTOS = [
    {
        "id": "eucerin-oil-control-drogasil",
        "nome": "Protetor Solar Facial Oil Control FPS 60",
        "marca": "Eucerin",
        "loja": "Drogasil",
        "preco_brl": None,
        "url_compra": "https://www.drogasil.com.br/eucerin-sun-protetor-solar-facial-gel-creme-oil-control-fps60.html",
        "imagem": None,
        "categoria": "Protetor solar facial",
        "pele": ["oleosa", "mista"],
        "cabelo": [],
        "descricao": "Protetor solar facial com controle de oleosidade e toque seco.",
        "motivo": "Indicado para peles oleosas e com tendência à acne.",
    },
    {
        "id": "eucerin-oil-control-oficial",
        "nome": "Protetor Solar Facial Oil Control FPS 60",
        "marca": "Eucerin",
        "loja": "Eucerin",
        "preco_brl": None,
        "url_compra": "https://www.eucerin.com.br/produtos/protecao-solar/oil-control-gel-creme-facial-fps-60",
        "imagem": None,
        "categoria": "Protetor solar facial",
        "pele": ["oleosa", "mista"],
        "cabelo": [],
        "descricao": "Protetor solar facial com textura gel-creme e efeito matificante.",
        "motivo": "A marca indica o produto para pele oleosa e com tendência acneica.",
    },
    {
        "id": "principia-gl02",
        "nome": "Gel de Limpeza GL-02",
        "marca": "Principia",
        "loja": "Principia",
        "preco_brl": None,
        "url_compra": "https://www.principiaskin.com/produtos/tensoativos/gel-de-limpeza-glicerina-pca-sodio-pele-senivel-gl-02.html",
        "imagem": None,
        "categoria": "Limpeza facial",
        "pele": ["oleosa", "sensivel"],
        "cabelo": [],
        "descricao": "Gel de limpeza com glicerina e PCA sódio.",
        "motivo": "A marca informa benefícios de controle da oleosidade e indicação para pele sensível.",
    },
    {
        "id": "lola-ondulados",
        "nome": "Ondulados Creme Texturizador 450g",
        "marca": "Lola Cosmetics",
        "loja": "Lola Cosmetics",
        "preco_brl": None,
        "url_compra": "https://www.lolacosmetics.com.br/products/ondulados-creme-texturizador-450g",
        "imagem": None,
        "categoria": "Creme para pentear",
        "pele": [],
        "cabelo": ["ondulado"],
        "descricao": "Finalizador que ajuda a definir ondas, controlar o frizz e proporcionar hidratação leve.",
        "motivo": "Produto desenvolvido para cabelos ondulados.",
    },
    {
        "id": "salonline-ondulados",
        "nome": "Creme para Pentear para Cabelos Ondulados",
        "marca": "Salon Line",
        "loja": "Salon Line",
        "preco_brl": None,
        "url_compra": "https://www.salonline.com.br/creme-para-pentear-finalizador",
        "imagem": None,
        "categoria": "Creme para pentear",
        "pele": [],
        "cabelo": ["ondulado"],
        "descricao": "Página da linha de finalizadores com opções para cabelos ondulados.",
        "motivo": "A marca apresenta opções específicas para cabelos ondulados.",
    },
]


def normalizar_texto(texto):
    if texto is None:
        return ""

    texto = str(texto).strip().lower()
    texto = unicodedata.normalize("NFKD", texto)

    return "".join(
        caractere
        for caractere in texto
        if not unicodedata.combining(caractere)
    )


def carregar_regras():
    if not ARQUIVO_REGRAS.exists():
        return []

    dados = pd.read_csv(ARQUIVO_REGRAS)
    resultado = []

    for _, linha in dados.iterrows():
        antecedentes = {
            item.strip()
            for item in str(linha["antecedents"]).split(",")
        }

        consequentes = {
            item.strip()
            for item in str(linha["consequents"]).split(",")
        }

        resultado.append(
            {
                "antecedentes": antecedentes,
                "consequentes": consequentes,
                "confidence": float(linha["confidence"]),
                "lift": float(linha["lift"]),
                "support": float(linha["support"]),
            }
        )

    return resultado


def carregar_catalogo():
    if not ARQUIVO_CATALOGO.exists():
        return {}

    dados = pd.read_csv(
        ARQUIVO_CATALOGO,
        dtype={
            "product_id": str,
            "category_id": str,
            "category_code": str,
        },
    )

    catalogo = {}

    for _, linha in dados.iterrows():
        produto_id = str(linha["product_id"])

        catalogo[produto_id] = {
            "product_id": produto_id,
            "nome": None,
            "brand": (
                None
                if pd.isna(linha["brand"])
                else str(linha["brand"])
            ),
            "category_id": (
                None
                if pd.isna(linha["category_id"])
                else str(linha["category_id"])
            ),
            "category_code": (
                None
                if pd.isna(linha["category_code"])
                else str(linha["category_code"])
            ),
            "price": (
                None
                if pd.isna(linha["price"])
                else float(linha["price"])
            ),
            "purchases": int(linha["purchases"]),
        }

    return catalogo


regras = carregar_regras()
catalogo = carregar_catalogo()


def buscar_produtos_por_perfil(tipo_pele, tipo_cabelo):
    pele = normalizar_texto(tipo_pele)
    cabelo = normalizar_texto(tipo_cabelo)

    encontrados = []

    for produto in PRODUTOS:
        peles_produto = {
            normalizar_texto(item)
            for item in produto["pele"]
        }

        cabelos_produto = {
            normalizar_texto(item)
            for item in produto["cabelo"]
        }

        combina_pele = bool(pele and pele in peles_produto)
        combina_cabelo = bool(cabelo and cabelo in cabelos_produto)

        if combina_pele or combina_cabelo:
            encontrados.append(produto.copy())

    return encontrados


def buscar_recomendacoes_apriori(produtos_comprados=None):
    comprados = {
        str(produto)
        for produto in (produtos_comprados or [])
    }

    recomendacoes = {}

    for regra in regras:
        if not regra["antecedentes"].issubset(comprados):
            continue

        for produto_id in regra["consequentes"]:
            if produto_id in comprados:
                continue

            pontuacao = (
                regra["lift"],
                regra["confidence"],
                regra["support"],
            )

            if (
                produto_id not in recomendacoes
                or pontuacao > recomendacoes[produto_id]
            ):
                recomendacoes[produto_id] = pontuacao

    ordenados = sorted(
        recomendacoes,
        key=lambda produto_id: recomendacoes[produto_id],
        reverse=True,
    )[:10]

    resultado = []

    for produto_id in ordenados:
        dados = catalogo.get(produto_id)

        if dados is None:
            continue

        resultado.append(
            {
                **dados,
                "id": produto_id,
                "marca": dados["brand"],
                "preco": dados["price"],
                "lift": recomendacoes[produto_id][0],
                "confidence": recomendacoes[produto_id][1],
                "support": recomendacoes[produto_id][2],
            }
        )

    return resultado


def recomendar_produtos(
    tipo_pele,
    tipo_cabelo,
    produtos_comprados=None,
):
    personalizados = buscar_produtos_por_perfil(
        tipo_pele,
        tipo_cabelo,
    )

    apriori = buscar_recomendacoes_apriori(
        produtos_comprados,
    )

    return {
        "personalizacao_perfil": personalizados,
        "mineracao_dados": apriori,
    }