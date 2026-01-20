from rest_framework import serializers
from .models import Project, Building, Template

class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = '__all__'

class BuildingSerializer(serializers.ModelSerializer):
    project_name = serializers.CharField(source='project.name', read_only=True)

    class Meta:
        model = Building
        fields = '__all__'

class TemplateSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(source='get_type_display', read_only=True)

    class Meta:
        model = Template
        fields = '__all__'

    def create(self, validated_data):
        # Auto-set name from filename if not provided
        if not validated_data.get('name'):
            file_obj = validated_data.get('file_path')
            if file_obj:
                validated_data['name'] = file_obj.name
        return super().create(validated_data)
