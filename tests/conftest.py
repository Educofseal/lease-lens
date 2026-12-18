import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "src"))
sys.path.insert(0, str(BASE))

# Um contrato no formato dos exemplos, com todos os campos.
CONTRATO = """CONTRATO DE LOCACAO RESIDENCIAL
Pelo presente instrumento, Ana Souza, LOCADOR,
e Gabriela Nunes, LOCATARIO, ajustam:
1. IMOVEL: Av. Paulista, 1092 - Curitiba/PR.
2. VALOR DO ALUGUEL: R$ 1800,00 mensais.
3. VIGENCIA: de 09/2024 a 09/2026.
4. REAJUSTE: anual, pelo indice IGP-M.
5. CAUCAO: R$ 3600,00.
E por estarem justos e contratados, assinam."""
