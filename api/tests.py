from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Task


class TaskViewSetTests(APITestCase):

    def setUp(self):
        self.task = Task.objects.create(
            title="Learn GitHub Actions",
            completed=False
        )

        self.completed_task = Task.objects.create(
            title="Learn Django",
            completed=True
        )

        self.list_url = reverse("task-list")
        self.detail_url = reverse(
            "task-detail",
            args=[self.task.pk]
        )

    def test_list_tasks(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_filter_completed_tasks(self):
        response = self.client.get(
            self.list_url,
            {"completed": "true"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_filter_invalid_completed_value(self):
        response = self.client.get(
            self.list_url,
            {"completed": "maybe"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_complete_task(self):
        url = reverse("task-complete", args=[self.task.pk])

        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.task.refresh_from_db()
        self.assertTrue(self.task.completed)

    def test_cannot_complete_already_completed_task(self):
        url = reverse(
            "task-complete",
            args=[self.completed_task.pk]
        )

        response = self.client.post(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_reopen_task(self):
        url = reverse(
            "task-reopen",
            args=[self.completed_task.pk]
        )

        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.completed_task.refresh_from_db()
        self.assertFalse(self.completed_task.completed)

    def test_reopen_already_open_task(self):
        url = reverse("task-reopen", args=[self.task.pk])

        response = self.client.post(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_retrieve_task(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], self.task.title)

    def test_delete_task(self):
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            Task.objects.filter(pk=self.task.pk).exists()
        )