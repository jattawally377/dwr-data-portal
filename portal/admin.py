from django.contrib import admin

from .models import Station, Parameter, Sensor, Reading, QCEvent


@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "station_type", "division", "is_active", "created_at")
    list_filter = ("station_type", "division", "is_active")
    search_fields = ("name", "location")
    filter_horizontal = ("assigned_officers",)


@admin.register(Parameter)
class ParameterAdmin(admin.ModelAdmin):
    list_display = ("name", "unit", "division", "min_value", "max_value")
    list_filter = ("division",)
    search_fields = ("name",)


@admin.register(Sensor)
class SensorAdmin(admin.ModelAdmin):
    list_display = ("identifier", "station", "is_active", "created_at")
    list_filter = ("is_active", "station")
    search_fields = ("identifier",)
    filter_horizontal = ("parameters",)
    readonly_fields = ("api_key",)


@admin.register(Reading)
class ReadingAdmin(admin.ModelAdmin):
    list_display = ("station", "parameter", "value", "measurement_time", "source_channel", "qc_status")
    list_filter = ("qc_status", "source_channel", "station", "parameter")
    date_hierarchy = "measurement_time"
    readonly_fields = ("entry_time",)


@admin.register(QCEvent)
class QCEventAdmin(admin.ModelAdmin):
    list_display = ("reading", "decision", "performed_by", "created_at")
    list_filter = ("decision",)
    date_hierarchy = "created_at"
