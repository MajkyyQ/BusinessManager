# Vlastní události vytvořené před přidáním barev dostanou jednu z osmi barev (podle čísla, ať je výsledek stejný při každém spuštění).
from django.db import migrations

BARVY = ["#1d4ed8", "#15803d", "#b91c1c", "#c2410c", "#7e22ce", "#be185d", "#0f766e", "#57534e"]


def obarvi(apps, schema_editor):
    U = apps.get_model("core", "KalendarUdalost")
    for u in U.objects.filter(typ="Vlastní událost", barva=""):
        U.objects.filter(pk=u.pk).update(barva=BARVY[u.pk % len(BARVY)])


class Migration(migrations.Migration):
    dependencies = [("core", "0026_kalendar_rozsah_a_barva")]
    operations = [migrations.RunPython(obarvi, migrations.RunPython.noop)]
