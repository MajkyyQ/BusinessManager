"""Zaokrouhlení peněžních částek na haléře.

Všude v aplikaci (položky dokladů, nabídka ze zakázky, data pro šablony, export ISDOC, platba na místě)
se částky zaokrouhlují stejně: matematicky, polovina nahoru (ROUND_HALF_UP), tj. 3,025 → 3,03.
Vestavěné round() by na Decimal použilo bankéřské zaokrouhlení (3,025 → 3,02) a částka v aplikaci
by se na hraniční hodnotě lišila od exportu ISDOC.
"""
from decimal import Decimal, ROUND_HALF_UP

HALER = Decimal("0.01")


def zaokrouhli(v):
    """Částka zaokrouhlená na haléře, polovina nahoru."""
    return Decimal(v or 0).quantize(HALER, ROUND_HALF_UP)


def s_dph(bez, sazba):
    """Cena s DPH z ceny bez DPH a sazby v procentech, zaokrouhlená na haléře."""
    return zaokrouhli(Decimal(bez or 0) * (1 + Decimal(sazba or 0) / 100))
