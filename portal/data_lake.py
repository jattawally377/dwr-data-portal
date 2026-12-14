import json
import uuid
from pathlib import Path

from django.conf import settings

from .models import Reading


def write_raw_snapshot(reading: Reading, raw_payload: dict) -> Path:
    """Write an immutable JSON snapshot of a submission to the data lake.

    Layout: data_lake/raw/<source_channel>/<YYYY>/<MM>/<DD>/reading_<id>_<uuid>.json
    Partitioned by date so a batch job can process one day's folder at a
    time without scanning the whole lake.
    """
    day = reading.measurement_time
    folder = (
        Path(settings.DATA_LAKE_ROOT)
        / "raw"
        / reading.source_channel
        / f"{day.year:04d}"
        / f"{day.month:02d}"
        / f"{day.day:02d}"
    )
    folder.mkdir(parents=True, exist_ok=True)

    snapshot = {
        "reading_id": reading.id,
        "station_id": reading.station_id,
        "station_name": reading.station.name,
        "parameter_id": reading.parameter_id,
        "parameter_name": reading.parameter.name,
        "value": reading.value,
        "measurement_time": reading.measurement_time.isoformat(),
        "entry_time": reading.entry_time.isoformat(),
        "source_channel": reading.source_channel,
        "submitted_by": reading.submitted_by.username if reading.submitted_by else None,
        "sensor_id": reading.sensor_id,
        "qc_status": reading.qc_status,
        "raw_payload": raw_payload,
    }

    file_path = folder / f"reading_{reading.id}_{uuid.uuid4().hex[:8]}.json"
    file_path.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    return file_path
