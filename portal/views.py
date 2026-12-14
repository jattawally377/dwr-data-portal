from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .data_lake import write_raw_snapshot
from .forms import ReadingForm
from .models import QCEvent, Reading, Station
from .qc import run_automated_checks


def field_officer_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.groups.filter(name="Field Officer").exists():
            return HttpResponseForbidden("This page is restricted to Field Officers.")
        return view_func(request, *args, **kwargs)
    return wrapper


def qc_officer_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.groups.filter(name="QC Officer").exists():
            return HttpResponseForbidden("This page is restricted to QC Officers.")
        return view_func(request, *args, **kwargs)
    return wrapper


def home(request):
    return render(request, 'portal/home.html')


def stations_list(request):
    stations = Station.objects.filter(is_active=True).order_by("name")
    return render(request, "portal/stations_list.html", {"stations": stations})


@field_officer_required
def submit_reading(request):
    if request.method == "POST":
        form = ReadingForm(request.POST, user=request.user)
        if form.is_valid():
            reading = form.save(commit=False)
            reading.source_channel = Reading.SourceChannel.FIELD
            reading.submitted_by = request.user
            reading.qc_status = Reading.QCStatus.RAW
            reading.save()
            run_automated_checks(reading)
            write_raw_snapshot(reading, request.POST.dict())
            messages.success(request, "Reading submitted.")
            return redirect("my_readings")
    else:
        form = ReadingForm(user=request.user)
    return render(request, "portal/submit_reading.html", {"form": form})


@field_officer_required
def my_readings(request):
    readings = Reading.objects.filter(submitted_by=request.user).select_related("station", "parameter")
    return render(request, "portal/my_readings.html", {"readings": readings})


@qc_officer_required
def review_queue(request):
    readings = (
        Reading.objects.filter(qc_status=Reading.QCStatus.RAW)
        .select_related("station", "parameter")
        .prefetch_related("qc_events")
    )
    rows = [(r, r.qc_events.filter(decision=QCEvent.Decision.FLAGGED).exists()) for r in readings]
    rows.sort(key=lambda pair: not pair[1])  # flagged first
    return render(request, "portal/review_queue.html", {"rows": rows})


@qc_officer_required
def review_reading(request, reading_id):
    reading = get_object_or_404(Reading, pk=reading_id, qc_status=Reading.QCStatus.RAW)
    flags = reading.qc_events.filter(decision=QCEvent.Decision.FLAGGED)

    if request.method == "POST":
        action = request.POST.get("action")
        note = request.POST.get("note", "").strip()

        if action == "validate":
            reading.qc_status = Reading.QCStatus.VALIDATED
            reading.save()
            QCEvent.objects.create(reading=reading, performed_by=request.user, decision=QCEvent.Decision.ACCEPTED, note=note)
            messages.success(request, "Reading validated.")
            return redirect("review_queue")

        elif action == "reject":
            if not note:
                messages.error(request, "A note is required to reject a reading.")
            else:
                reading.qc_status = Reading.QCStatus.REJECTED
                reading.save()
                QCEvent.objects.create(reading=reading, performed_by=request.user, decision=QCEvent.Decision.REJECTED, note=note)
                messages.success(request, "Reading rejected.")
                return redirect("review_queue")

        elif action == "correct":
            corrected_value = request.POST.get("corrected_value", "").strip()
            if not corrected_value or not note:
                messages.error(request, "A corrected value and a note are required to correct a reading.")
            else:
                Reading.objects.create(
                    station=reading.station,
                    parameter=reading.parameter,
                    value=float(corrected_value),
                    measurement_time=reading.measurement_time,
                    source_channel=reading.source_channel,
                    submitted_by=reading.submitted_by,
                    sensor=reading.sensor,
                    qc_status=Reading.QCStatus.VALIDATED,
                    corrects=reading,
                    audit_note=note,
                )
                reading.qc_status = Reading.QCStatus.REJECTED
                reading.save()
                QCEvent.objects.create(reading=reading, performed_by=request.user, decision=QCEvent.Decision.CORRECTED, note=note)
                messages.success(request, "Correction recorded.")
                return redirect("review_queue")

    return render(request, "portal/review_reading.html", {"reading": reading, "flags": flags})
