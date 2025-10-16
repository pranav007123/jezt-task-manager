from rest_framework import viewsets, permissions, status, filters
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import Task, models 
from .serializers import TaskSerializer, ProjectSerializer, Project
from users.models import User
from django.db.models import Count, Q
from django.contrib.auth import get_user_model

class IsAuthenticatedAndRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all().order_by('-created_at')
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticatedAndRole]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Task.objects.all().order_by('-created_at')
        elif user.role == 'manager':
            return Task.objects.filter(created_by=user).order_by('-created_at')
        else:  # intern
            return Task.objects.filter(assigned_to=user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        user = request.user

        if user.role == 'intern':
            if instance.assigned_to_id != user.id:
                return Response({'detail': 'Not allowed'}, status=status.HTTP_403_FORBIDDEN)
            if set(request.data.keys()) - {'status'}:
                return Response({'detail': 'Intern can only update status'}, status=status.HTTP_403_FORBIDDEN)

        if user.role in ('admin',) or instance.created_by_id == user.id:
            return super().update(request, *args, **kwargs)

        return Response({'detail': 'Not allowed'}, status=status.HTTP_403_FORBIDDEN)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        user = request.user
        if user.role == 'admin' or instance.created_by_id == user.id:
            return super().destroy(request, *args, **kwargs)
        return Response({'detail': 'Not allowed'}, status=status.HTTP_403_FORBIDDEN)
    


User = get_user_model()

class TaskSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        # Show only manager’s tasks if role = manager
        if user.role == 'manager':
            tasks = Task.objects.filter(created_by=user)
        elif user.role == 'intern':
            tasks = Task.objects.filter(assigned_to=user)
        else:  # admin
            tasks = Task.objects.all()

        total_tasks = tasks.count()
        completed_tasks = tasks.filter(status='completed').count()
        pending_tasks = tasks.filter(status='pending').count()

        # Workload distribution
        tasks_per_user = (
            User.objects.filter(assigned_tasks__isnull=False)
            .annotate(task_count=Count('assigned_tasks'))
            .values('username', 'task_count')
        )

        summary_data = {
            "total": total_tasks,
            "completed": completed_tasks,
            "pending": pending_tasks,
            "tasks_per_user": list(tasks_per_user)
        }
        return Response(summary_data)


class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all().order_by('-created_at')
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticatedAndRole]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
