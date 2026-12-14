from django.core.management.base import BaseCommand
from django.db.models import Avg, Max, Min
from django.db.models.functions import TruncDate

from portal.models import QCEvent, Reading
from warehouse.models import DailyStationParameterSummary


class Command(BaseCommand):
    help = (
        "Recompute the warehouse's daily station/parameter summaries from Readings. "
        "Intended to run on a schedule (cron / Windows Task Scheduler) as the batch "
        "half of the pipeline, alongside the sensor API's real-time ingestion."
    )

    def handle(self, *args, **options):
        groups = (
            Reading.objects.annotate(day=TruncDate("measurement_time"))
            .values("station_id", "parameter_id", "day")
            .distinct()
        )

        created = 0
        updated = 0

        for group in groups:
            station_id = group["station_id"]
            parameter_id = group["parameter_id"]
            day = group["day"]

            day_readings = Reading.objects.filter(
                station_id=station_id, parameter_id=parameter_id, measurement_time__date=day
            )
            validated = day_readings.filter(qc_status=Reading.QCStatus.VALIDATED)
            flagged = day_readings.filter(qc_events__decision=QCEvent.Decision.FLAGGED).distinct()
            agg = validated.aggregate(min_value=Min("value"), max_value=Max("value"), avg_value=Avg("value"))

            _, was_created = DailyStationParameterSummary.objects.update_or_create(
                station_id=station_id,
                parameter_id=parameter_id,
                date=day,
                defaults={
                    "reading_count": day_readings.count(),
                    "validated_count": validated.count(),
                    "flagged_count": flagged.count(),
                    "min_value": agg["min_value"],
                    "max_value": agg["max_value"],
                    "avg_value": agg["avg_value"],
                },
            )
            created += int(was_created)
            updated += int(not was_created)

        self.stdout.write(self.style.SUCCESS(
            f"Batch pipeline complete: {created} summaries created, {updated} updated."
        ))
