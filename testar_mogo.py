#!/usr/bin/env python3
"""Script simples para testar o endpoint ValidaComandaCatraca da API do Mogo."""

import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def carregar_env(caminho: Path) -> None:
    if not caminho.exists():
        return
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        os.environ.setdefault(chave.strip(), valor.strip())


def consultar_comanda(base_url: str, endpoint: str, token: str, comanda: str) -> None:
    query = urllib.parse.urlencode({"comanda": comanda})
    url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}?{query}"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Token {token}",
            "Accept": "application/json",
        },
        method="GET",
    )

    inicio = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            corpo = resp.read().decode("utf-8", errors="replace")
            ms = (time.perf_counter() - inicio) * 1000
            print(f"comanda={comanda} | HTTP {resp.getcode()} | {ms:.1f}ms | {corpo}")
    except urllib.error.HTTPError as exc:
        corpo = exc.read().decode("utf-8", errors="replace")
        ms = (time.perf_counter() - inicio) * 1000
        print(f"comanda={comanda} | HTTP {exc.code} | {ms:.1f}ms | {corpo or exc.reason}")
    except urllib.error.URLError as exc:
        ms = (time.perf_counter() - inicio) * 1000
        print(f"comanda={comanda} | ERRO DE REDE | {ms:.1f}ms | {exc.reason}")


def main() -> None:
    carregar_env(Path(__file__).resolve().parent / ".env")

    base_url = os.environ.get("MOGO_API_BASE_URL", "https://app3.mogogourmet.com.br")
    endpoint = os.environ.get("MOGO_API_ENDPOINT", "/Lemon/ValidaComandaCatraca")
    token = os.environ.get("MOGO_API_TOKEN", "")

    if not token:
        print("ERRO: defina MOGO_API_TOKEN no arquivo .env", file=sys.stderr)
        sys.exit(1)

    comandas = sys.argv[1:] or ["0001"]
    for comanda in comandas:
        consultar_comanda(base_url, endpoint, token, comanda)


if __name__ == "__main__":
    main()
