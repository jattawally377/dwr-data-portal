from .models import QCEvent, Reading

RATE_OF_CHANGE_FRACTION = 0.5


def run_automated_checks(reading):
    """Range and rate-of-change checks on a freshly created raw Reading.

    Flags implausible values by writing a QCEvent (performed_by=None marks
    it as automated); leaves qc_status alone so a QC officer still makes
    the final call.
    """
    reasons = []
    parameter = reading.parameter

    if not (parameter.min_value <= reading.value <= parameter.max_value):
        reasons.append(
            f"Value {reading.value} is outside the expected range "
            f"[{parameter.min_value}, {parameter.max_value}] {parameter.unit}."
        )

    # Compare only against the last validated reading, so one bad raw value
    # doesn't cascade into flagging every reading that follows it.
    previous = (
        Reading.objects.filter(
            station=reading.station,
            parameter=parameter,
            measurement_time__lt=reading.measurement_time,
            qc_status=Reading.QCStatus.VALIDATED,
        )
        .exclude(pk=reading.pk)
        .order_by("-measurement_time")
        .first()
    )
    if previous is not None:
        span = parameter.max_value - parameter.min_value
        threshold = span * RATE_OF_CHANGE_FRACTION
        jump = abs(reading.value - previous.value)
        if threshold > 0 and jump > threshold:
            reasons.append(
                f"Value jumped by {jump} from the previous reading ({previous.value}), "
                f"more than {RATE_OF_CHANGE_FRACTION:.0%} of the parameter's expected range."
            )

    if reasons:
        QCEvent.objects.create(
            reading=reading,
            performed_by=None,
            decision=QCEvent.Decision.FLAGGED,
            note=" ".join(reasons),
        )

    return reasons
