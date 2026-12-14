from rest_framework.response import Response
from rest_framework.status import HTTP_201_CREATED
from rest_framework.views import APIView

from .api_auth import HasSensorKey, SensorKeyAuthentication
from .data_lake import write_raw_snapshot
from .models import QCEvent, Reading
from .qc import run_automated_checks
from .serializers import SensorReadingSerializer


class SensorReadingIngestView(APIView):
    authentication_classes = [SensorKeyAuthentication]
    permission_classes = [HasSensorKey]

    def post(self, request):
        sensor = request.auth
        serializer = SensorReadingSerializer(data=request.data, context={"sensor": sensor})
        serializer.is_valid(raise_exception=True)

        reading = Reading.objects.create(
            station=sensor.station,
            parameter=serializer.validated_data["parameter"],
            value=serializer.validated_data["value"],
            measurement_time=serializer.validated_data["measurement_time"],
            source_channel=Reading.SourceChannel.SENSOR,
            sensor=sensor,
            qc_status=Reading.QCStatus.RAW,
        )

        flags = run_automated_checks(reading)
        if not flags:
            reading.qc_status = Reading.QCStatus.VALIDATED
            reading.save()
            QCEvent.objects.create(
                reading=reading,
                performed_by=None,
                decision=QCEvent.Decision.ACCEPTED,
                note="Automated validation: passed range and rate-of-change checks.",
            )

        write_raw_snapshot(reading, dict(request.data))

        return Response(
            {"id": reading.id, "qc_status": reading.qc_status, "flags": flags},
            status=HTTP_201_CREATED,
        )
