from django.db import migrations

# Placeholder ranges pending review by a hydrology/meteorology domain expert.
PARAMETERS = [
    {"name": "Water Level", "unit": "m", "division": "hydrology", "min_value": 0, "max_value": 15},
    {"name": "Conductivity", "unit": "µS/cm", "division": "hydrology", "min_value": 0, "max_value": 60000},
    {"name": "Rainfall", "unit": "mm", "division": "hydrology", "min_value": 0, "max_value": 500},
    {"name": "Air Temperature", "unit": "°C", "division": "meteorology", "min_value": 10, "max_value": 50},
]


def seed_parameters(apps, schema_editor):
    Parameter = apps.get_model("portal", "Parameter")
    for entry in PARAMETERS:
        Parameter.objects.get_or_create(name=entry["name"], defaults=entry)


def remove_parameters(apps, schema_editor):
    Parameter = apps.get_model("portal", "Parameter")
    Parameter.objects.filter(name__in=[p["name"] for p in PARAMETERS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("portal", "0003_parameter_station_division_station_station_type_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_parameters, remove_parameters),
    ]
