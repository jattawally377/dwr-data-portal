import secrets

from django.conf import settings
from django.db import models


class Division(models.TextChoices):
    HYDROLOGY = "hydrology", "Hydrology"
    METEOROLOGY = "meteorology", "Meteorology"
    BOTH = "both", "Both"


class Station(models.Model):
    class StationType(models.TextChoices):
        STAFFED = "staffed", "Staffed"
        SENSOR = "sensor", "Sensor"
        BOTH = "both", "Both"

    name = models.CharField(max_length=200)
    location = models.CharField(max_length=200, help_text="Town, region or river basin")
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    station_type = models.CharField(max_length=10, choices=StationType.choices, default=StationType.STAFFED)
    division = models.CharField(max_length=11, choices=Division.choices, default=Division.HYDROLOGY)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    assigned_officers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="assigned_stations",
        blank=True,
        help_text="Field officers permitted to submit readings for this station",
    )

    def __str__(self):
        return self.name


class Parameter(models.Model):
    name = models.CharField(max_length=100)
    unit = models.CharField(max_length=30)
    division = models.CharField(max_length=11, choices=Division.choices)
    min_value = models.FloatField(help_text="Lower bound used by automated range checks")
    max_value = models.FloatField(help_text="Upper bound used by automated range checks")

    def __str__(self):
        return f"{self.name} ({self.unit})"


def generate_api_key():
    return secrets.token_hex(20)


class Sensor(models.Model):
    identifier = models.CharField(max_length=100, unique=True)
    station = models.ForeignKey(Station, on_delete=models.CASCADE, related_name="sensors")
    parameters = models.ManyToManyField(Parameter, related_name="sensors")
    api_key = models.CharField(max_length=64, unique=True, default=generate_api_key)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.identifier


class Reading(models.Model):
    class SourceChannel(models.TextChoices):
        FIELD = "field", "Field officer"
        SENSOR = "sensor", "Sensor"

    class QCStatus(models.TextChoices):
        RAW = "raw", "Raw"
        PROVISIONAL = "provisional", "Provisional"
        VALIDATED = "validated", "Validated"
        REJECTED = "rejected", "Rejected"

    station = models.ForeignKey(Station, on_delete=models.CASCADE, related_name="readings")
    parameter = models.ForeignKey(Parameter, on_delete=models.PROTECT, related_name="readings")
    value = models.FloatField()
    measurement_time = models.DateTimeField(help_text="When the value was actually measured")
    entry_time = models.DateTimeField(auto_now_add=True, help_text="When the value was recorded in the portal")
    source_channel = models.CharField(max_length=6, choices=SourceChannel.choices)
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="submitted_readings",
        help_text="Set for field submissions",
    )
    sensor = models.ForeignKey(
        Sensor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="readings",
        help_text="Set for sensor submissions",
    )
    qc_status = models.CharField(max_length=12, choices=QCStatus.choices, default=QCStatus.RAW)
    corrects = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="corrections",
        help_text="Points to the raw reading this row corrects, if any",
    )
    audit_note = models.TextField(blank=True)

    class Meta:
        ordering = ["-measurement_time"]

    def __str__(self):
        return f"{self.station.name} — {self.parameter.name} — {self.measurement_time}"


class QCEvent(models.Model):
    class Decision(models.TextChoices):
        ACCEPTED = "accepted", "Accepted"
        CORRECTED = "corrected", "Corrected"
        REJECTED = "rejected", "Rejected"
        FLAGGED = "flagged", "Flagged"

    reading = models.ForeignKey(Reading, on_delete=models.CASCADE, related_name="qc_events")
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Blank if the check was automated",
    )
    decision = models.CharField(max_length=10, choices=Decision.choices)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reading} — {self.decision}"
