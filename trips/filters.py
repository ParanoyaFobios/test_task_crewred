import django_filters

from .models import Project


class ProjectFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr="icontains")
    start_date = django_filters.DateFromToRangeFilter()
    is_completed = django_filters.BooleanFilter()

    class Meta:
        model = Project
        fields = ["is_completed", "start_date"]
