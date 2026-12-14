@echo off
rem Runs the nightly batch pipeline. Run from the project folder with the project's Python environment active.
cd /d %~dp0
if not exist logs mkdir logs
echo ---- %date% %time% ---- >> logs\batch_pipeline.log
python manage.py run_batch_pipeline >> logs\batch_pipeline.log 2>&1
