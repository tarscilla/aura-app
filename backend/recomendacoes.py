import unicodedata
from pathlib import Path

import pandas as pd

from imagens import preencher_imagens


PASTA_DADOS = Path(__file__).resolve().parent / "dados" / "cosmetics"
ARQUIVO_REGRAS = PASTA_DADOS / "regras_apriori.csv"
ARQUIVO_CATALOGO = PASTA_DADOS / "catalogo_cosmeticos.csv"
ARQUIVO_ENRIQUECIMENTO = PASTA_DADOS / "enriquecimento_produtos.csv"


PRODUTOS = [
        {
        "id": "cerave-oil-control-drogasil",
        "nome": "Loção Hidratante Facial Oil Control 52g",
        "marca": "CeraVe",
        "loja": "Drogasil",
        "preco_brl": None,
        "url_compra": "https://www.drogasil.com.br/cerave-locao-facial-oil-control-52g-1073919.html",
        "imagem": "https://cdn.gbmedia.com.br/images/w_1500,f_webp,fl_progressive,q_auto:eco,w_800/v1/imagens/product/MP347584/5510c90f-3090-4419-bc22-f5f8335eca75-mp347584-locao-hidratante-facial-cerave-oil-control-52g.png",
        "categoria": "Hidratante facial",
        "pele": ["oleosa", "mista"],
        "cabelo": [],
        "descricao": "Hidratante facial ultraleve com 3 ceramidas essenciais, niacinamida e ácido hialurônico.",
        "motivo": "Indicado para peles mistas a oleosas: ajuda a absorver o excesso de oleosidade e deixa acabamento matte.",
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
        "imagem": "https://www.lolacosmetics.com.br/cdn/shop/files/11048006_5bc05f5c-2e85-46fd-9d42-d404dd2d81f1.png?v=1790264205&width=1080",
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
        "imagem": "https://cdn.gbmedia.com.br/images/w_1500,f_webp,fl_progressive,q_auto:eco,w_800/v1/imagens/products/76565/76565_a.png",
        "categoria": "Creme para pentear",
        "pele": [],
        "cabelo": ["ondulado"],
        "descricao": "Página da linha de finalizadores com opções para cabelos ondulados.",
        "motivo": "A marca apresenta opções específicas para cabelos ondulados.",
    },
    {
        "id": "cerave-locao-facial-hidratante-drogasil",
        "nome": "Loção Facial Hidratante 52ml",
        "marca": "CeraVe",
        "loja": "Drogasil",
        "preco_brl": None,
        "url_compra": "https://www.drogasil.com.br/cerave-locao-facial-hidratante-52ml-821850.html",
        "imagem": None,
        "categoria": "Hidratante facial",
        "pele": ["normal", "seca"],
        "cabelo": [],
        "descricao": "Loção facial leve, com ceramidas e ácido hialurônico, sem perfume.",
        "motivo": "Desenvolvida para peles normais a secas: hidrata sem obstruir os poros e ajuda a restaurar a barreira da pele.",
    },
    {
        "id": "lola-meu-cacho-minha-vida-drogasil",
        "nome": "Creme de Pentear Meu Cacho Minha Vida 500g",
        "marca": "Lola Cosmetics",
        "loja": "Drogasil",
        "preco_brl": None,
        "url_compra": "https://www.drogasil.com.br/lola-cosmetics-meu-cacho-minha-vida-creme-de-pentear-500g-676876.html",
        "imagem": None,
        "categoria": "Creme para pentear",
        "pele": [],
        "cabelo": ["cacheado", "crespo"],
        "descricao": "Creme multifuncional que desembaraça, hidrata e ajuda a definir os cachos.",
        "motivo": "Feito para cabelos cacheados e crespos; também pode ser usado nos dias seguintes para reativar os cachos.",
    },
    {
        "id": "lola-cachinho-feliz-chocolate-drogasil",
        "nome": "Cachinho Feliz Chocolate Creme de Pentear 450g",
        "marca": "Lola Cosmetics",
        "loja": "Drogasil",
        "preco_brl": None,
        "url_compra": "https://www.drogasil.com.br/lola-cosmetics-cachinho-feliz-chocolate-creme-de-pentear-450g-1409429.html",
        "imagem": None,
        "categoria": "Creme para pentear",
        "pele": [],
        "cabelo": ["cacheado", "crespo"],
        "descricao": "Creme de pentear que nutre, suaviza e fortalece os cachos.",
        "motivo": "Desenvolvido para cabelos cacheados com curvaturas de 3B a 4C.",
    },
    {
        "id": "elseve-liso-dos-sonhos-drogasil",
        "nome": "Creme para Pentear Liso dos Sonhos 250ml",
        "marca": "L'Oréal Paris Elseve",
        "loja": "Drogasil",
        "preco_brl": None,
        "url_compra": "https://www.drogasil.com.br/elseve-creme-para-pentear-liso-dos-sonhos-250ml-1227102.html",
        "imagem": None,
        "categoria": "Creme para pentear",
        "pele": [],
        "cabelo": ["liso"],
        "descricao": "Creme para pentear sem enxágue que ajuda a controlar o frizz em fios lisos.",
        "motivo": "Indicado para cabelos lisos e com frizz.",
    },
    {
        "id": "seda-liso-perfeito-drogasil",
        "nome": "Creme para Pentear Cocriações Liso Perfeito 300ml",
        "marca": "Seda",
        "loja": "Drogasil",
        "preco_brl": None,
        "url_compra": "https://www.drogasil.com.br/creme-para-pentear-seda-cocriacoes-liso-perfeito-300ml-665752.html",
        "imagem": None,
        "categoria": "Creme para pentear",
        "pele": [],
        "cabelo": ["liso"],
        "descricao": "Creme com tecnologia seladora de lisos e proteína de seda, que alinha os fios.",
        "motivo": "Desenvolvido para cabelos lisos, naturais ou alisados, e pode ser usado diariamente.",
    },
    {
        "id": "salonline-hidra-nutricao-drogasil",
        "nome": "Creme de Pentear Hidra Nutrição Intensa Óleo de Coco 1L",
        "marca": "Salon Line",
        "loja": "Drogasil",
        "preco_brl": None,
        "url_compra": "https://www.drogasil.com.br/salon-line-creme-de-pentear-hidra-nutricao-intensa-oleo-de-coco-vegano-cabelos-lisos-ondulados-cacheados-e-crespos-1-l-863293.html",
        "imagem": None,
        "categoria": "Creme para pentear",
        "pele": [],
        "cabelo": ["liso", "ondulado", "cacheado", "crespo"],
        "descricao": "Creme de pentear vegano com óleo de coco que hidrata e nutre os fios.",
        "motivo": "Indicado para todos os tipos de cabelo: liso, ondulado, cacheado e crespo.",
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


def carregar_enriquecimento():
    """Nome, descrição e imagem dos produtos do Kaggle (a base original não tem)."""
    if not ARQUIVO_ENRIQUECIMENTO.exists():
        return {}

    dados = pd.read_csv(ARQUIVO_ENRIQUECIMENTO, dtype=str).fillna("")
    resultado = {}

    for _, linha in dados.iterrows():
        produto_id = str(linha.get("product_id", "")).strip()
        nome = str(linha.get("nome", "")).strip()
        descricao = str(linha.get("descricao", "")).strip()

        if not (produto_id and nome and descricao):
            continue

        resultado[produto_id] = {
            "nome": nome,
            "descricao": descricao,
            "imagem": str(linha.get("imagem_url", "")).strip(),
            "url_compra": str(linha.get("url_compra", "")).strip(),
        }

    return resultado


regras = carregar_regras()
catalogo = carregar_catalogo()
enriquecimento = carregar_enriquecimento()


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

    return preencher_imagens(encontrados)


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
        extra = enriquecimento.get(produto_id)

        if dados is None:
            continue

        # com a tabela de enriquecimento, só recomenda produtos com nome e descrição
        if enriquecimento and extra is None:
            continue

        resultado.append(
            {
                **dados,
                **(extra or {}),
                "id": produto_id,
                "marca": dados["brand"],
                "preco": dados["price"],
                "lift": recomendacoes[produto_id][0],
                "confidence": recomendacoes[produto_id][1],
                "support": recomendacoes[produto_id][2],
            }
        )

    # fallback: sem regra aplicável, usa os produtos mais comprados
    if not resultado:
        populares = sorted(
            (
                p for p in catalogo.values()
                if p["product_id"] not in comprados
                and (not enriquecimento or p["product_id"] in enriquecimento)
            ),
            key=lambda p: p["purchases"],
            reverse=True,
        )[:10]

        resultado = [
            {
                **p,
                **enriquecimento.get(p["product_id"], {}),
                "id": p["product_id"],
                "marca": p["brand"],
                "preco": p["price"],
                "lift": None,
                "confidence": None,
                "support": None,
            }
            for p in populares
        ]

    # imagem pela página de compra (og:image), quando só houver url_compra
    return preencher_imagens(resultado)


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