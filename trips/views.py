from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .filters import ProjectFilter
from .models import Project, ProjectPlace
from .pagination import StandardResultsSetPagination
from .serializers import ProjectPlaceSerializer, ProjectSerializer


class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.prefetch_related("places").all()
    serializer_class = ProjectSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ProjectFilter
    search_fields = ["name", "description"]
    ordering_fields = ["created_at", "start_date", "name", "is_completed"]
    ordering = ["-created_at"]

    def destroy(self, request, *args, **kwargs):
        """
        Business logic: Project cannot be deleted if at least one
        of its places is already marked as visited.
        """
        project = self.get_object()

        if project.places.filter(is_visited=True).exists():
            return Response(
                {"error": "Cannot delete a project that has visited places."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=["get", "post"], url_path="places")
    def manage_places(self, request, pk=None):
        """
        GET  /api/projects/{id}/places/ - List places in the project (paginated, filterable)
        POST /api/projects/{id}/places/ - Add a new place to the project
        """
        project = self.get_object()

        if request.method == "GET":
            places = project.places.all()

            is_visited = request.query_params.get("is_visited")
            if is_visited is not None:
                places = places.filter(
                    is_visited=is_visited.lower() in ("true", "1", "yes")
                )

            external_id = request.query_params.get("external_id")
            if external_id:
                places = places.filter(external_id=external_id)

            page = self.paginate_queryset(places)
            serializer = ProjectPlaceSerializer(page if page is not None else places, many=True)
            if page is not None:
                return self.get_paginated_response(serializer.data)
            return Response(serializer.data)

        if request.method == "POST":
            if project.places.count() >= 10:
                return Response(
                    {"error": "Project already has the maximum of 10 places."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            serializer = ProjectPlaceSerializer(data=request.data)
            if serializer.is_valid():
                try:
                    serializer.save(project=project)
                    ProjectSerializer._update_project_completion_status(project)
                    return Response(serializer.data, status=status.HTTP_201_CREATED)
                except IntegrityError:
                    return Response(
                        {"error": "This place is already added to the project."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(
        detail=True,
        methods=["get", "put", "patch"],
        url_path="places/(?P<place_id>[^/.]+)",
    )
    def detail_place(self, request, pk=None, place_id=None):
        """
        GET   /api/projects/{id}/places/{place_id}/ - Get a specific place
        PUT   /api/projects/{id}/places/{place_id}/ - Update a place completely
        PATCH /api/projects/{id}/places/{place_id}/ - Partial update (notes, status)
        """
        project = self.get_object()
        place = get_object_or_404(ProjectPlace, project=project, id=place_id)

        if request.method == "GET":
            serializer = ProjectPlaceSerializer(place)
            return Response(serializer.data)

        partial = request.method == "PATCH"
        serializer = ProjectPlaceSerializer(place, data=request.data, partial=partial)

        if serializer.is_valid():
            serializer.save()
            ProjectSerializer._update_project_completion_status(project)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
