"""Pravidla pro heslo k účtu (AUTH_PASSWORD_VALIDATORS v config/settings.py).

Heslo musí mít aspoň 8 znaků a obsahovat velké písmeno, číslici a speciální znak (cokoli, co není
písmeno ani číslice, např. - . ! ?). Kontroluje se všude, kde se heslo zadává: v průvodci prvním
spuštěním (účet hlavního administrátora) a ve formuláři zaměstnance.
"""
from django.core.exceptions import ValidationError

MIN_DELKA = 8
PRAVIDLA = f"Aspoň {MIN_DELKA} znaků, z toho jedno velké písmeno, jedna číslice a jeden speciální znak (např. - . ! ?)."


class SlozitostHesla:
    """Délka a složení hesla; chyby se vypíší česky všechny najednou."""

    def validate(self, heslo, user=None):
        chyby = []
        if len(heslo) < MIN_DELKA: chyby.append(f"Heslo musí mít aspoň {MIN_DELKA} znaků.")
        if not any(z.isupper() for z in heslo): chyby.append("Heslo musí obsahovat aspoň jedno velké písmeno.")
        if not any(z.isdigit() for z in heslo): chyby.append("Heslo musí obsahovat aspoň jednu číslici.")
        if not any(not z.isalnum() for z in heslo): chyby.append("Heslo musí obsahovat aspoň jeden speciální znak (např. - . ! ?).")
        if chyby: raise ValidationError(chyby, code="slabe_heslo")

    def get_help_text(self):
        return PRAVIDLA
