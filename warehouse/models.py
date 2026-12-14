from django.db import models

from portal.models import Parameter, Station


class DailyStationParameterSummary(models.Model):
    """Warehouse (gold) layer: one row per station, parameter and day.

    Built by the batch pipeline from validated Readings only, since those
    are the values the project treats as trustworthy for reporting.
    Raw/flagged/rejected readings are counted but not aggregated into the
    min/max/avg, so a bad value awaiting QC review can't skew a report.
    """

    station = models.ForeignKey(Station, on_delete=models.CASCADE, related_name="daily_summaries")
    parameter = models.ForeignKey(Parameter, on_delete=models.CASCADE, related_name="daily_summaries")
    date = models.DateField()

    reading_count = models.PositiveIntegerField(default=0, help_text="All readings that day, any QC status")
    validated_count = models.PositiveIntegerField(default=0)
    flagged_count = models.PositiveIntegerField(default=0)

    min_value = models.FloatField(null=True, blank=True, help_text="Computed over validated readings only")
    max_value = models.FloatField(null=True, blank=True)
    avg_value = models.FloatField(null=True, blank=True)

    computed_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["station", "parameter", "date"], name="one_summary_per_station_parameter_day")
        ]
        ordering = ["-date"]

    def __str__(self):
        return f"{self.station.name} — {self.parameter.name} — {self.date}"
