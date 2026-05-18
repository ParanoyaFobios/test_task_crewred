from django.db import models

class Project(models.Model):
    name = models.CharField(max_length=255, verbose_name="Name of the trip")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    start_date = models.DateField(blank=True, null=True, verbose_name="Start date")
    is_completed = models.BooleanField(default=False, verbose_name="Completed")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class ProjectPlace(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='places',
        verbose_name="Project"
    )
    external_id = models.CharField(max_length=100, verbose_name="ID of the place in the external API")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    is_visited = models.BooleanField(default=False, verbose_name="Visited")
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('project', 'external_id')
        ordering = ['added_at']

    def __str__(self):
        return f"Place {self.external_id} in project {self.project.name}"