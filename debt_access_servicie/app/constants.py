"""Constantes de negocio (SPEC §3). Decimales e IGTF como constantes, no mágicos."""
from decimal import Decimal

# Decimales por regla
DECIMALS_4 = 4  # monto factorizado, IGTF, monto en Bs
DECIMALS_6 = 6  # factor de conversión

# IGTF: 3 % (constante)
IGTF_RATE = Decimal("0.03")

# Marcadores de origen / catálogo
ARADIAL_RECURRENCY_YES = "Si"  # recurrency="Si" => aplica factor con rate
DEBT_NOT_EXIST_MSG = "Debt Not Exist"
USD_CURRENCY_ID = "840"  # ISO 4217

# Motivos considerados "sin factor"
MOTIVE_NONE = "0"
