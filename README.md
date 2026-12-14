# Hydrological data portal (prototype)

A self initiated prototype, built April to July 2026, of a data entry and quality control portal for the Department of Water Resources (DWR) of The Gambia. It is not deployed and no DWR staff use it. It contains no DWR data.

## The problem

Hydrological readings reach DWR from many stations. Errors are easier to catch at entry than after archiving, and each value needs its source, collector and check status.

## What it does

- Staff log in and belong to one of four groups: Field Officer, QC Officer, Division Analyst and Administrator (`portal/migrations/0002_create_staff_groups.py`).
- Field officers can submit readings only for the stations assigned to them.
- Each new reading is checked for range and rate of change against the last validated value (`portal/qc.py`); failures go to a review queue for the QC officer.
- Sensors can push readings through an API authenticated with a per sensor key (`portal/api_auth.py`, `portal/api_views.py`).
- Raw submissions land in a data lake, and a nightly batch pipeline moves validated readings only into a warehouse (`warehouse/management/commands/run_batch_pipeline.py`).
- Raw values are never overwritten; a correction is a new linked record.

Parameter ranges in the seed migration are placeholders, not DWR values. There are no automated tests yet (`portal/tests.py` is empty).

## How to run

Requires Python and the packages in `requirements.txt` (Django and Django REST Framework).

1. Copy `.env.example` to `.env`, or set the same variables in your shell, and generate a secret key with the command shown in the file.
2. `python manage.py migrate`
3. `python manage.py createsuperuser`
4. `python manage.py runserver`

`run_batch_pipeline.bat` runs the nightly pipeline on Windows (for example from Task Scheduler).
