from django import forms

from .models import Reading, Station


class ReadingForm(forms.ModelForm):
    class Meta:
        model = Reading
        fields = ["station", "parameter", "value", "measurement_time"]
        widgets = {
            "measurement_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["station"].queryset = user.assigned_stations.all() if user else Station.objects.none()
