"""Extracao de campos (src/fields.py) a partir do texto do contrato."""
import pytest

from conftest import CONTRATO
from fields import extrair_campos


def test_contrato_completo_tem_todos_os_campos_e_confianca_total():
    r = extrair_campos(CONTRATO)
    assert r["campos"] == {
        "locador": "Ana Souza",
        "locatario": "Gabriela Nunes",
        "endereco": "Av. Paulista, 1092 - Curitiba/PR",
        "aluguel": "1800",
        "vigencia_inicio": "09/2024",
        "vigencia_fim": "09/2026",
        "indice_reajuste": "IGP-M",
    }
    assert r["confianca"] == 1.0


def test_endereco_nao_para_no_ponto_de_abreviacao():
    # o bug que motivou o regex atual: "Av." truncava o endereco em "Av"
    r = extrair_campos(CONTRATO.replace("Av. Paulista", "R. Dr. Arnaldo"))
    assert r["campos"]["endereco"] == "R. Dr. Arnaldo, 1092 - Curitiba/PR"


def test_aluguel_com_ponto_de_milhar():
    r = extrair_campos(CONTRATO.replace("R$ 1800,00 mensais", "R$ 12.500,00 mensais"))
    assert r["campos"]["aluguel"] == "12500"


def test_fim_da_vigencia_vem_da_clausula_de_vigencia():
    # antes, qualquer "a 12." no texto (como "Quadra 12.") virava a data de fim
    texto = CONTRATO.replace("Av. Paulista, 1092", "Quadra 12. Lote 3")
    assert extrair_campos(texto)["campos"]["vigencia_fim"] == "09/2026"


def test_campos_ausentes_baixam_a_confianca():
    sem_indice = CONTRATO.replace("4. REAJUSTE: anual, pelo indice IGP-M.\n", "")
    r = extrair_campos(sem_indice)
    assert r["campos"]["indice_reajuste"] is None
    assert r["confianca"] == round(6 / 7, 2)


def test_texto_vazio_nao_quebra():
    r = extrair_campos("")
    assert set(r["campos"].values()) == {None}
    assert r["confianca"] == 0


@pytest.mark.parametrize("indice", ["IPCA", "IGP-M", "INPC", "IVAR"])
def test_indices_de_reajuste(indice):
    texto = CONTRATO.replace("IGP-M", indice)
    assert extrair_campos(texto)["campos"]["indice_reajuste"] == indice


def test_maiusculas_e_minusculas_nao_importam():
    assert extrair_campos(CONTRATO.lower())["campos"]["aluguel"] == "1800"
