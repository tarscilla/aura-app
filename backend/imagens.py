"""Resolve a imagem de um produto a partir da página de compra (og:image).

Usa apenas a biblioteca padrão. O resultado fica em cache em memória para
não buscar a mesma página a cada requisição do app.
"""
import re
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from urllib.parse import urljoin
from urllib.request import Request, urlopen

TIMEOUT_SEGUNDOS = 4
LIMITE_BYTES = 600_000

_CABECALHOS = {
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "pt-BR,pt;q=0.9",
}

_META = re.compile(r"<meta\b[^>]*>", re.IGNORECASE)
_ATTR = re.compile(r'([\w:-]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')')
_CHAVES = ("og:image:secure_url", "og:image", "twitter:image", "twitter:image:src")

# url_compra -> url da imagem (ou "" quando não foi possível obter)
_cache: dict[str, str] = {}


def extrair_imagem(html: str, url_base: str) -> str:
    encontrados = {}

    for tag in _META.findall(html):
        attrs = {
            m.group(1).lower(): unescape(m.group(2) or m.group(3) or "")
            for m in _ATTR.finditer(tag)
        }
        chave = (attrs.get("property") or attrs.get("name") or "").lower()
        conteudo = attrs.get("content", "").strip()

        if chave in _CHAVES and conteudo and chave not in encontrados:
            encontrados[chave] = conteudo

    for chave in _CHAVES:
        if chave in encontrados:
            return urljoin(url_base, encontrados[chave])

    return ""


def buscar_imagem(url_pagina: str) -> str:
    if url_pagina in _cache:
        return _cache[url_pagina]

    imagem = ""

    try:
        req = Request(url_pagina, headers=_CABECALHOS)
        with urlopen(req, timeout=TIMEOUT_SEGUNDOS) as resp:
            html = resp.read(LIMITE_BYTES).decode("utf-8", errors="ignore")
        imagem = extrair_imagem(html, url_pagina)
    except Exception:
        imagem = ""

    # Só guarda sucesso; falhas são tentadas de novo na próxima requisição.
    if imagem:
        _cache[url_pagina] = imagem

    return imagem


def preencher_imagens(produtos: list[dict]) -> list[dict]:
    """Preenche 'imagem' dos produtos que não têm, buscando em paralelo."""
    pendentes = [
        p for p in produtos
        if not p.get("imagem") and p.get("url_compra")
    ]

    if not pendentes:
        return produtos

    with ThreadPoolExecutor(max_workers=len(pendentes)) as pool:
        urls = list(pool.map(lambda p: buscar_imagem(p["url_compra"]), pendentes))

    for produto, url in zip(pendentes, urls):
        if url:
            produto["imagem"] = url

    return produtos
