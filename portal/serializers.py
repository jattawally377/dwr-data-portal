from rest_framework import serializers

from .models import Parameter


class SensorReadingSerializer(serializers.Serializer):
    parameter = serializers.PrimaryKeyRelatedField(queryset=Parameter.objects.all())
    value = serializers.FloatField()
    measurement_time = serializers.DateTimeField()

    def validate_parameter(self, parameter):
        sensor = self.context["sensor"]
        if not sensor.parameters.filter(pk=parameter.pk).exists():
            raise serializers.ValidationError("This sensor is not registered to measure that parameter.")
        return parameter
