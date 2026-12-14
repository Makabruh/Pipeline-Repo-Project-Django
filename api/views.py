from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.response import Response

from .models import Task
from .serializers import TaskSerializer


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["date_created", "title", "estimated_time"]
    ordering = ["-date_created"]

    def get_queryset(self):
        queryset = super().get_queryset()

        completed = self.request.query_params.get("completed")

        if completed is not None:
            if completed.lower() not in ["true", "false"]:
                raise ValidationError({
                    "completed": "Must be either 'true' or 'false'."
                })

            queryset = queryset.filter(
                completed=completed.lower() == "true"
            )

        return queryset

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        task = self.get_object()

        if task.completed:
            return Response(
                {"detail": "Task is already completed."},
                status=status.HTTP_400_BAD_REQUEST
            )

        task.completed = True
        task.save()

        return Response(
            self.get_serializer(task).data,
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"])
    def reopen(self, request, pk=None):
        task = self.get_object()

        if not task.completed:
            return Response(
                {"detail": "Task is already open."},
                status=status.HTTP_400_BAD_REQUEST
            )

        task.completed = False
        task.save()

        return Response(
            self.get_serializer(task).data,
            status=status.HTTP_200_OK
        )