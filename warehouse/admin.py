from django.contrib import admin

from .models import DailyStationParameterSummary


@admin.register(DailyStationParameterSummary)
class DailyStationParameterSummaryAdmin(admin.ModelAdmin):
    list_display = ("station", "parameter", "date", "reading_count", "validated_count", "flagged_count", "min_value", "max_value", "avg_value")
    list_filter = ("station", "parameter")
    date_hierarchy = "date"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
