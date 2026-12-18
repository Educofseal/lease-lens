"""Consultas sobre a carteira (src/query.py), com a data de hoje fixa."""
import sqlite3
from datetime import datetime

import pytest

import query
from store import criar_tabela, salvar


class _Hoje(datetime):
    @classmethod
    def today(cls):
        return cls(2026, 10, 15)


@pytest.fixture
def con(monkeypatch):
    monkeypatch.setattr(query, "datetime", _Hoje)
    c = sqlite3.connect(":memory:")
    criar_tabela(c)
    linhas = [
        # arquivo, locatario, aluguel, fim, indice, confianca
        ("a.pdf", "Ana", "1000", "11/2026", "IPCA", 1.0),    # 17 dias
        ("b.pdf", "Bia", "2000", "01/2027", "IPCA", 1.0),    # 78 dias
        ("c.pdf", "Caio", "3000", "06/2027", "IGP-M", 1.0),  # fora da janela
        ("d.pdf", "Duda", "4000", "09/2026", "IGP-M", 0.86), # ja venceu
        ("e.pdf", "Edu", None, None, None, 0.43),            # extracao ruim
    ]
    for arquivo, loc, aluguel, fim, indice, conf in linhas:
        salvar(c, arquivo, {"locatario": loc, "aluguel": aluguel,
                            "vigencia_fim": fim, "indice_reajuste": indice}, conf)
    yield c
    c.close()


def test_vencendo_em_90_dias_ordenado_por_urgencia(con):
    assert [(a, d) for a, _, _, d in query.vencendo_em(con, 90)] == [("a.pdf", 17), ("b.pdf", 78)]


def test_janela_menor(con):
    assert [a for a, *_ in query.vencendo_em(con, 30)] == ["a.pdf"]


def test_contrato_vencido_fica_negativo_na_carteira(con):
    dias = {c["arquivo"]: c["dias_restantes"] for c in query.carteira(con)}
    assert dias["d.pdf"] < 0
    assert dias["e.pdf"] is None


def test_resumo_ignora_aluguel_vazio_na_media(con):
    r = query.resumo_carteira(con)
    assert r["total"] == 5
    assert r["aluguel_medio"] == 2500  # AVG do SQL ignora NULL
    assert dict((i, q) for i, q, _ in r["por_indice"]) == {"IPCA": 2, "IGP-M": 2, None: 1}


def test_com_problema_ordena_pela_menor_confianca(con):
    assert query.com_problema(con) == [("e.pdf", 0.43), ("d.pdf", 0.86)]


def test_painel_junta_tudo(con):
    p = query.painel(con, 90)
    assert p["total"] == 5
    assert p["receita_mensal"] == 10000
    assert [v["arquivo"] for v in p["vencendo"]] == ["a.pdf", "b.pdf"]
    assert len(p["contratos"]) == 5


@pytest.mark.parametrize("fim", [None, "", "13/2026", "2026", "ab/cd"])
def test_data_invalida_nao_quebra(fim):
    assert query._dias_ate(fim) is None


def test_aluguel_salvo_como_inteiro():
    c = sqlite3.connect(":memory:")
    criar_tabela(c)
    salvar(c, "x.pdf", {"aluguel": "12500"}, 1.0)
    assert c.execute("SELECT aluguel FROM contratos").fetchone()[0] == 12500
