"""
AURA - Bloco 3 de Mineração de Dados (dataset de skincare e cabelo da Sephora)

Recomenda produtos de SKINCARE e CABELO (o tema do AURA) com:
  - Apriori: produtos que as mesmas usuárias avaliam bem juntos;
  - Filtragem colaborativa (usuária e item) a partir das notas;
  - Produtos mais bem avaliados por tipo de pele.

DADOS DE ENTRADA (Kaggle: "Sephora Products and Skincare Reviews")
    product_info.csv      -> product_id, product_name, brand_name, price_usd, highlights,
                             primary_category, secondary_category, tertiary_category
    reviews_*.csv         -> author_id, product_id, rating, is_recommended, skin_type,
                             submission_time
Coloque os arquivos em data/sephora_raw/ ou deixe vazio para baixar com o kagglehub.
Se alguma coluna estiver diferente, o script mostra as colunas encontradas e para.

SUPOSIÇÕES (declare no relatório)
  * "Cesta" = conjunto de produtos que uma mesma usuária avaliou com nota >= 4.
    Não é compra: é avaliação positiva. Isso muda o sentido das regras.
  * 'purchases' no catálogo = nº de avaliações positivas (mantém o nome para o backend).
  * price é em dólares (USD), como no dataset.

COMO RODAR
    pip install -r requirements.txt
    python aura_mineracao_sephora.py

Os arquivos regras_apriori.csv, catalogo_cosmeticos.csv e enriquecimento_produtos.csv
saem em saida_sephora/ no formato que o backend já lê. NADA é sobrescrito no backend:
revise e copie para backend/dados/cosmetics/ (com backup).
"""
import ast
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mlxtend.frequent_patterns import apriori, association_rules

# ----------------------------------------------------------------------
# CONFIGURAÇÃO
# ----------------------------------------------------------------------
SEED = 42
BASE = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
DIR_RAW = BASE / "data" / "sephora_raw"
DIR_SAIDA = BASE / "saida_sephora"
DIR_SAIDA.mkdir(parents=True, exist_ok=True)

KAGGLE_SLUG = "nadyinky/sephora-products-and-skincare-reviews"  # confira na página do dataset
KAGGLE_ARQUIVOS = []  # [] = baixa tudo; ou liste, ex.: ["product_info.csv", "reviews_0-250.csv"]

CATEGORIAS_TEMA = {"Skincare", "Hair"}
NOTA_POSITIVA = 4
PELE_PT = {"dry": "seca", "oily": "oleosa", "combination": "mista", "normal": "normal"}
CATEGORIA_PT = {"Skincare": "Cuidados com a pele", "Hair": "Cabelos"}

# Apriori
TAM_MAX_CESTA = 25
LADDER_SUPORTE = [0.003, 0.002, 0.0015, 0.001, 0.0007, 0.0005]  # tenta do maior ao menor
MIN_REGRAS_DESEJADAS = 30
MIN_CONFIANCA = 0.1
MIN_LIFT = 1.5
K_REGRAS = 3

# Filtragem colaborativa
TOP_PRODUTOS_CF = 1000
MIN_POSITIVAS_USUARIA = 5
MAX_USUARIAS_CF = 2000
K = 5

# Populares por tipo de pele
MIN_AVALIACOES_PELE = 30

rng = np.random.default_rng(SEED)

COL_PROD = ["product_id", "product_name", "brand_name", "price_usd", "highlights",
            "primary_category", "secondary_category", "tertiary_category"]
COL_REV = ["author_id", "product_id", "rating", "is_recommended", "skin_type", "submission_time"]


# ----------------------------------------------------------------------
# 1. EXTRAÇÃO
# ----------------------------------------------------------------------
def localizar_arquivos():
    prod = sorted(DIR_RAW.rglob("product_info.csv"))
    revs = sorted(DIR_RAW.rglob("reviews_*.csv"))
    if prod and revs:
        return prod[0], revs
    try:
        import kagglehub
    except ImportError:
        sys.exit(f"Sem arquivos em {DIR_RAW}/ e sem kagglehub (pip install kagglehub).")
    if KAGGLE_ARQUIVOS:
        caminhos = [Path(kagglehub.dataset_download(KAGGLE_SLUG, path=n)) for n in KAGGLE_ARQUIVOS]
        pasta_arquivos = caminhos
    else:
        pasta = Path(kagglehub.dataset_download(KAGGLE_SLUG))
        print("dataset baixado em:", pasta)
        pasta_arquivos = sorted(pasta.rglob("*.csv"))
    prod = [a for a in pasta_arquivos if a.name == "product_info.csv"]
    revs = sorted(a for a in pasta_arquivos if a.name.startswith("reviews_"))
    if not prod or not revs:
        sys.exit("Não encontrei product_info.csv e reviews_*.csv. Arquivos: "
                 + ", ".join(a.name for a in pasta_arquivos))
    return prod[0], revs


def exigir_colunas(arq, necessarias):
    cab = pd.read_csv(arq, nrows=0).columns.tolist()
    faltam = [c for c in necessarias if c not in cab]
    if faltam:
        sys.exit(f"{arq.name}: colunas ausentes {faltam}\nColunas encontradas: {cab}")


def carregar():
    arq_prod, arqs_rev = localizar_arquivos()
    rel = []

    def reg(etapa, antes, depois, obs=""):
        rel.append({"etapa": etapa, "registros_antes": antes, "registros_depois": depois,
                    "obs": obs})

    exigir_colunas(arq_prod, COL_PROD)
    prod = pd.read_csv(arq_prod, usecols=COL_PROD, dtype=str)
    n = len(prod)
    prod = prod[prod["primary_category"].isin(CATEGORIAS_TEMA)].copy()
    prod["price_usd"] = pd.to_numeric(prod["price_usd"], errors="coerce")
    prod = prod.drop_duplicates(subset="product_id")
    reg("produtos do tema (Skincare e Hair)", n, len(prod), ", ".join(sorted(CATEGORIAS_TEMA)))

    partes = []
    for a in arqs_rev:
        exigir_colunas(a, COL_REV)
        print("lendo", a.name)
        partes.append(pd.read_csv(a, usecols=COL_REV, dtype=str))
    rev = pd.concat(partes, ignore_index=True)
    reg("avaliações lidas", len(rev), len(rev))

    n = len(rev)
    rev = rev.dropna(subset=["author_id", "product_id", "rating"])
    reg("nulos em campos essenciais removidos", n, len(rev), "author_id, product_id, rating")

    n = len(rev)
    rev["rating"] = pd.to_numeric(rev["rating"], errors="coerce")
    rev = rev[rev["rating"].between(1, 5)]
    reg("notas fora de 1-5 removidas", n, len(rev))

    n = len(rev)
    rev = rev[rev["product_id"].isin(prod["product_id"])]
    reg("avaliações de produtos fora do tema removidas", n, len(rev))

    n = len(rev)
    rev = (rev.sort_values("submission_time")
           .drop_duplicates(subset=["author_id", "product_id"], keep="last"))
    reg("duplicidades (usuária+produto) removidas", n, len(rev), "fica a avaliação mais recente")

    rev["tipo_pele"] = rev["skin_type"].str.strip().str.lower().map(PELE_PT).fillna("nao_informado")
    reg("tipo de pele padronizado (ausente mantido explícito)", len(rev), len(rev),
        f"{(rev['tipo_pele'] == 'nao_informado').mean():.1%} sem tipo de pele")

    rel = pd.DataFrame(rel)
    print("\n[LIMPEZA]")
    print(rel.to_string(index=False))
    rel.to_csv(DIR_SAIDA / "relatorio_limpeza.csv", index=False)
    return prod, rev[["author_id", "product_id", "rating", "tipo_pele"]]


# ----------------------------------------------------------------------
# 2. EXPLORATÓRIA
# ----------------------------------------------------------------------
def explorar(prod, rev):
    print(f"\n[EDA] avaliações: {len(rev)} | usuárias: {rev['author_id'].nunique()} | "
          f"produtos avaliados: {rev['product_id'].nunique()}")
    print("[EDA] notas:\n" + rev["rating"].value_counts().sort_index().to_string())
    print("[EDA] tipo de pele:\n" + rev["tipo_pele"].value_counts().to_string())
    por_u = rev.groupby("author_id").size()
    print(f"[EDA] avaliações por usuária: média {por_u.mean():.2f} | com 2+ avaliações: "
          f"{(por_u >= 2).mean():.1%}")
    rev["rating"].value_counts().sort_index().plot(kind="bar", color="#c2185b",
                                                   title="Distribuição das notas")
    plt.tight_layout()
    plt.savefig(DIR_SAIDA / "eda_notas.png", dpi=150)
    plt.close()


# ----------------------------------------------------------------------
# 3. APRIORI
# ----------------------------------------------------------------------
def montar_cestas(rev):
    pos = rev[rev["rating"] >= NOTA_POSITIVA]
    cestas = pos.groupby("author_id")["product_id"].apply(frozenset)
    n = len(cestas)
    cestas = cestas[(cestas.map(len) >= 2) & (cestas.map(len) <= TAM_MAX_CESTA)]
    print(f"[APRIORI] usuárias com avaliações positivas: {n} -> cestas de 2 a {TAM_MAX_CESTA} "
          f"produtos: {len(cestas)}")
    return cestas


def minerar(cestas_itens, min_sup):
    n = len(cestas_itens)
    cont = pd.Series([i for s in cestas_itens for i in s]).value_counts()
    frequentes = cont[cont >= min_sup * n].index.tolist()
    if len(frequentes) < 2:
        return pd.DataFrame()
    if len(frequentes) > 3000:
        sys.exit(f"{len(frequentes)} itens frequentes: aumente o suporte mínimo.")
    pos = {p: i for i, p in enumerate(frequentes)}
    m = np.zeros((n, len(frequentes)), dtype=bool)
    for r, s in enumerate(cestas_itens):
        for p in s:
            if p in pos:
                m[r, pos[p]] = True
    oh = pd.DataFrame(m, columns=frequentes)
    oh = oh[oh.sum(axis=1) >= 2]
    freq = apriori(
    oh,
    min_support=min_sup,
    use_colnames=True,
    max_len=3,
    low_memory=True
    )
    if freq.empty:
        return pd.DataFrame()
    try:
        regras = association_rules(freq, metric="confidence", min_threshold=MIN_CONFIANCA)
    except TypeError:  # versões novas do mlxtend
        regras = association_rules(freq, num_itemsets=len(oh), metric="confidence",
                                   min_threshold=MIN_CONFIANCA)
    regras = regras[(regras["lift"] >= MIN_LIFT) & (regras["consequents"].map(len) == 1)]
    return regras.sort_values(["lift", "confidence"], ascending=False).reset_index(drop=True)


def minerar_com_ladder(cestas_itens):
    for ms in LADDER_SUPORTE:
        regras = minerar(cestas_itens, ms)
        print(f"  suporte mínimo {ms}: {len(regras)} regras")
        if len(regras) >= MIN_REGRAS_DESEJADAS:
            return regras, ms
    return regras, ms


def avaliar_apriori(cestas):
    h = pd.util.hash_pandas_object(pd.Series(cestas.index.astype(str)), index=False).values
    teste = pd.Series(h % 5 == 0, index=cestas.index)
    tr, te = cestas[~teste], cestas[teste]
    regras, ms = minerar_com_ladder(tr.tolist())
    populares = pd.Series([i for s in tr for i in s]).value_counts().index.tolist()
    hits_r = hits_p = cobertas = total = 0
    for cesta in te:
        if len(cesta) < 3:
            continue
        oculto = rng.choice(sorted(cesta))
        resto = cesta - {oculto}
        total += 1
        cand = {}
        for _, r in regras.iterrows():
            if r["antecedents"] <= resto:
                c = next(iter(r["consequents"]))
                if c not in resto:
                    cand[c] = max(cand.get(c, 0), r["confidence"] * r["lift"])
        rec = [c for c, _ in sorted(cand.items(), key=lambda x: -x[1])][:K_REGRAS]
        cobertas += bool(rec)
        hits_r += oculto in rec
        hits_p += oculto in [p for p in populares if p not in resto][:K_REGRAS]
    m = {"cestas_treino": len(tr), "cestas_teste_avaliadas": total,
         "suporte_minimo_usado": ms, "regras_treino": len(regras),
         f"hit_rate@{K_REGRAS}_apriori": round(hits_r / max(total, 1), 4),
         f"hit_rate@{K_REGRAS}_popularidade": round(hits_p / max(total, 1), 4),
         "cobertura_apriori": round(cobertas / max(total, 1), 4)}
    print("\n[APRIORI] avaliação (esconde 1 produto da cesta de teste):", m)
    return m


# ----------------------------------------------------------------------
# 4. FILTRAGEM COLABORATIVA
# ----------------------------------------------------------------------

def montar_matriz(rev):
    pos = rev[rev["rating"] >= NOTA_POSITIVA].copy()

    top = pos["product_id"].value_counts().head(
        TOP_PRODUTOS_CF
    ).index

    pos = pos[pos["product_id"].isin(top)]

    # Identifica primeiro as usuárias com avaliações suficientes
    contagem = pos.groupby("author_id")["product_id"].nunique()

    elegiveis = contagem[
        contagem >= MIN_POSITIVAS_USUARIA
    ].index

    # Limita as usuárias ANTES de construir a matriz
    if len(elegiveis) > MAX_USUARIAS_CF:
        elegiveis = pd.Series(elegiveis).sample(
            n=MAX_USUARIAS_CF,
            random_state=SEED
        ).tolist()

    pos = pos[pos["author_id"].isin(elegiveis)]

    # Constrói a matriz somente com as usuárias selecionadas
    val = pos.groupby(
        ["author_id", "product_id"]
    )["rating"].max().unstack(fill_value=0)

    print(
        f"[CF] matriz {val.shape[0]} usuárias x "
        f"{val.shape[1]} produtos | "
        f"esparsidade {1 - (val.values > 0).mean():.1%}"
    )

    return val


def cosseno(a):
    n = np.linalg.norm(a, axis=1, keepdims=True)
    n[n == 0] = 1
    a = a / n
    return a @ a.T


def pontuar(R, metodo, vizinhos=20):
    if metodo == "item":
        s = cosseno(R.T)
        np.fill_diagonal(s, 0)
        return R @ s
    if metodo == "usuario":
        s = cosseno(R)
        np.fill_diagonal(s, 0)
        corte = -np.sort(-s, axis=1)[:, vizinhos - 1:vizinhos]
        return np.where(s >= corte, s, 0) @ R
    return np.tile(R.sum(axis=0), (R.shape[0], 1))  # popularidade


def avaliar_cf(R, k=K, frac=0.2, min_itens=MIN_POSITIVAS_USUARIA):
    rs = np.random.default_rng(SEED)
    treino = R.copy()
    ocultos = {}
    for i in range(R.shape[0]):
        pos = np.flatnonzero(R[i] > 0)
        if len(pos) >= min_itens:
            h = rs.choice(pos, max(1, round(frac * len(pos))), replace=False)
            treino[i, h] = 0
            ocultos[i] = set(h)
    linhas = []
    for metodo in ("popularidade", "usuario", "item"):
        s = np.where(treino > 0, -np.inf, pontuar(treino, metodo))
        rec = np.argsort(-s, axis=1)[:, :k]
        p = r = h_ = nd = 0.0
        for i, oc in ocultos.items():
            ac = [1 if j in oc else 0 for j in rec[i]]
            p += sum(ac) / k
            r += sum(ac) / len(oc)
            h_ += 1 if sum(ac) else 0
            dcg = sum(a / np.log2(x + 2) for x, a in enumerate(ac))
            idcg = sum(1 / np.log2(x + 2) for x in range(min(len(oc), k)))
            nd += dcg / idcg
        n = max(len(ocultos), 1)
        linhas.append({"metodo": metodo, f"precision@{k}": p / n, f"recall@{k}": r / n,
                       f"hit_rate@{k}": h_ / n, f"ndcg@{k}": nd / n, "usuarias_avaliadas": n})
    m = pd.DataFrame(linhas).round(4)
    print("\n[CF] avaliação (esconde 20% dos produtos bem avaliados de cada usuária):")
    print(m.to_string(index=False))
    return m


# ----------------------------------------------------------------------
# 5. POPULARES POR TIPO DE PELE
# ----------------------------------------------------------------------
def populares_por_pele(prod, rev):
    d = rev[rev["tipo_pele"] != "nao_informado"]
    g = (d.groupby(["tipo_pele", "product_id"])["rating"]
         .agg(nota_media="mean", avaliacoes="size").reset_index())
    g = g[g["avaliacoes"] >= MIN_AVALIACOES_PELE]
    g = (g.sort_values(["tipo_pele", "nota_media", "avaliacoes"], ascending=[True, False, False])
         .groupby("tipo_pele").head(10))
    g = g.merge(prod[["product_id", "product_name", "brand_name"]], on="product_id", how="left")
    g["nota_media"] = g["nota_media"].round(2)
    g.to_csv(DIR_SAIDA / "populares_por_pele.csv", index=False)
    print(f"\n[PELE] produtos mais bem avaliados por tipo de pele: {len(g)} linhas")
    return g


# ----------------------------------------------------------------------
# 6. ARQUIVOS PARA O BACKEND
# ----------------------------------------------------------------------
def destaques(texto, limite=3):
    try:
        itens = ast.literal_eval(texto) if isinstance(texto, str) else []
        return [str(i) for i in itens][:limite]
    except Exception:  # noqa: BLE001
        return []


def montar_catalogo(prod, rev):
    pos = rev[rev["rating"] >= NOTA_POSITIVA].groupby("product_id").size().rename("purchases")
    c = prod.merge(pos, left_on="product_id", right_index=True, how="left")
    c["purchases"] = c["purchases"].fillna(0).astype(int)
    for col in ("secondary_category", "tertiary_category"):
        c[col] = c[col].fillna("")
    cat = pd.DataFrame({
        "product_id": c["product_id"],
        "brand": c["brand_name"],
        "category_id": c["primary_category"].str.lower(),
        "category_code": (c["primary_category"] + "." + c["secondary_category"] + "."
                          + c["tertiary_category"]).str.lower().str.replace(r"[^a-z0-9.]+", "_",
                                                                              regex=True),
        "price": c["price_usd"],
        "purchases": c["purchases"],
    })
    enr = []
    for _, r in c.iterrows():
        partes = [CATEGORIA_PT.get(r["primary_category"], r["primary_category"])]
        partes += [x for x in (r["secondary_category"], r["tertiary_category"]) if x]
        desc = " · ".join(partes)
        d = destaques(r["highlights"])
        if d:
            desc += ". Destaques: " + ", ".join(d)
        enr.append({"product_id": r["product_id"], "nome": r["product_name"],
                    "descricao": desc, "url_compra": "", "imagem_url": ""})
    return cat, pd.DataFrame(enr)


# ----------------------------------------------------------------------
# EXECUÇÃO
# ----------------------------------------------------------------------
def main():
    print("== 1. Extração e limpeza ==")
    prod, rev = carregar()

    print("\n== 2. Análise exploratória ==")
    explorar(prod, rev)

    print("\n== 3. Apriori ==")
    cestas = montar_cestas(rev)
    m_ap = avaliar_apriori(cestas)
    pd.DataFrame([m_ap]).to_csv(DIR_SAIDA / "metricas_apriori.csv", index=False)
    print("regras finais (toda a base):")
    regras, ms = minerar_com_ladder(cestas.tolist())
    out = regras.copy()
    out["antecedents"] = out["antecedents"].map(lambda s: ",".join(sorted(s)))
    out["consequents"] = out["consequents"].map(lambda s: ",".join(sorted(s)))
    out.to_csv(DIR_SAIDA / "regras_apriori.csv", index=False)
    if not regras.empty:
        nomes = prod.set_index("product_id")["product_name"].to_dict()
        top = out.head(10).copy()
        top["antecedente"] = top["antecedents"].map(
            lambda s: " + ".join(nomes.get(i, i) for i in s.split(",")))
        top["consequente"] = top["consequents"].map(
            lambda s: " + ".join(nomes.get(i, i) for i in s.split(",")))
        print(top[["antecedente", "consequente", "support", "confidence", "lift"]]
              .to_string(index=False))
        plt.figure(figsize=(7, 5))
        sc = plt.scatter(regras["support"], regras["confidence"], c=regras["lift"],
                         cmap="RdPu", s=50, edgecolor="k")
        plt.colorbar(sc, label="lift")
        plt.xlabel("suporte")
        plt.ylabel("confiança")
        plt.title("Regras de associação (produtos)")
        plt.tight_layout()
        plt.savefig(DIR_SAIDA / "regras_apriori.png", dpi=150)
        plt.close()

    print("\n== 4. Filtragem colaborativa ==")
    R = montar_matriz(rev)
    if R.shape[0] >= 100:
        met = avaliar_cf(R.values)
        met.to_csv(DIR_SAIDA / "metricas_cf.csv", index=False)
        met.set_index("metodo")[[f"precision@{K}", f"recall@{K}", f"hit_rate@{K}",
                                 f"ndcg@{K}"]].plot(kind="bar", figsize=(8, 5),
                                                    colormap="RdPu", edgecolor="k")
        plt.title("Filtragem colaborativa x popularidade")
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.savefig(DIR_SAIDA / "metricas_cf.png", dpi=150)
        plt.close()
    else:
        print("[CF] poucas usuárias; reduza MIN_POSITIVAS_USUARIA.")

    print("\n== 5. Populares por tipo de pele ==")
    populares_por_pele(prod, rev)

    print("\n== 6. Arquivos para o backend ==")
    cat, enr = montar_catalogo(prod, rev)
    cat.to_csv(DIR_SAIDA / "catalogo_cosmeticos.csv", index=False)
    enr.to_csv(DIR_SAIDA / "enriquecimento_produtos.csv", index=False)
    print(f"catálogo: {len(cat)} produtos | regras: {len(regras)}")
    print(f"\nPronto. Resultados em {DIR_SAIDA}/")
    print("Copie regras_apriori.csv, catalogo_cosmeticos.csv e enriquecimento_produtos.csv "
          "para backend/dados/cosmetics/ (faça backup antes).")


if __name__ == "__main__":
    main()
