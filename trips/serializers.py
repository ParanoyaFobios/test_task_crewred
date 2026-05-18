from rest_framework import serializers
from .models import Project, ProjectPlace
from .services import ArtInstituteService

class ProjectPlaceSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)

    class Meta:
        model = ProjectPlace
        fields = ['id', 'external_id', 'notes', 'is_visited']

    def validate_external_id(self, value):
        """Validation: Is this place exists in Art Institute API"""
        if self.instance and self.instance.external_id == value:
            return value

        if not ArtInstituteService.validate_place_exists(value):
            raise serializers.ValidationError(f"Place with ID '{value}' not found in Art Institute API.")
        return value


class ProjectSerializer(serializers.ModelSerializer):
    places = ProjectPlaceSerializer(many=True, required=False)

    class Meta:
        model = Project
        fields = ['id', 'name', 'description', 'start_date', 'is_completed', 'places']
        read_only_fields = ['is_completed']

    def validate_places(self, value):
        """Validation: Validates the list of places when creating/updating a project"""
        if len(value) > 10:
            raise serializers.ValidationError("Project cannot contain more than 10 places.")

        external_ids = [item['external_id'] for item in value]
        if len(external_ids) != len(set(external_ids)):
            raise serializers.ValidationError("Cannot add the same place to the project twice.")

        return value

    def create(self, validated_data):
        """Custom method for creating a project with nested places (Writable Nested Serializer)"""
        places_data = validated_data.pop('places', [])

        if not places_data:
            raise serializers.ValidationError({"places": "Project must contain at least 1 place."})

        if len(places_data) > 10:
            raise serializers.ValidationError({"places": "Maximum 10 places allowed."})

        project = Project.objects.create(**validated_data)

        for place_data in places_data:
            ProjectPlace.objects.create(project=project, **place_data)

        self._update_project_completion_status(project)
        return project

    def update(self, instance, validated_data):
        """Update project information (ignores nested places, for which separate endpoints will be used)"""
        instance.name = validated_data.get('name', instance.name)
        instance.description = validated_data.get('description', instance.description)
        instance.start_date = validated_data.get('start_date', instance.start_date)
        instance.save()
        return instance

    @staticmethod
    def _update_project_completion_status(project):
        """Helper method to check and update the completion status of a project"""
        places = project.places.all()
        if places.exists() and all(place.is_visited for place in places):
            project.is_completed = True
        else:
            project.is_completed = False
        project.save()