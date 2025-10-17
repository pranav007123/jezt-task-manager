from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from django.contrib.auth import get_user_model
from .models import Task, Project
from .serializers import TaskSerializer, ProjectSerializer

User = get_user_model()


# ✅ Custom permission to ensure user is authenticated
class IsAuthenticatedAndRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated


# ✅ Task Management ViewSet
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
        else:  # Intern
            return Task.objects.filter(assigned_to=user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        user = request.user
        data_keys = set(request.data.keys())

        print(f"🔍 UPDATE Request by {user.username} ({user.role}) for Task {instance.id}")
        print("🔍 Assigned To:", instance.assigned_to_id)
        print("🔍 Request Data:", request.data)

    # ✅ Intern can only update status of their own task
        if user.role == 'intern':
            if instance.assigned_to_id != user.id:
                return Response({'detail': 'Task not assigned to you.'}, status=status.HTTP_403_FORBIDDEN)
            if data_keys != {'status'}:
                return Response({'detail': 'Interns can only update task status.'}, status=status.HTTP_403_FORBIDDEN)

            # ✅ Update only the status field safely
            instance.status = request.data.get('status', instance.status)
            instance.save()
            serializer = self.get_serializer(instance)
            return Response(serializer.data, status=status.HTTP_200_OK)

        # ✅ Managers & Admins: full update access
        if user.role in ('admin', 'manager') or instance.created_by_id == user.id:
            return super().update(request, *args, **kwargs)

        return Response({'detail': 'Not allowed'}, status=status.HTTP_403_FORBIDDEN)

# ✅ Dashboard Summary View
class TaskSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        # Role-based filtering
        if user.role == 'manager':
            tasks = Task.objects.filter(created_by=user)
        elif user.role == 'intern':
            tasks = Task.objects.filter(assigned_to=user)
        else:  # admin
            tasks = Task.objects.all()

        total_tasks = tasks.count()
        completed_tasks = tasks.filter(status='completed').count()
        pending_tasks = tasks.filter(status='pending').count()

        # Workload distribution for visualization (optional)
        tasks_per_user = (
            User.objects.filter(assigned_tasks__isnull=False)
            .annotate(task_count=Count('assigned_tasks'))
            .values('username', 'task_count')
        )

        summary_data = {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
            "tasks_per_user": list(tasks_per_user),
        }
        return Response(summary_data)


# ✅ Project ViewSet
class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all().order_by('-created_at')
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticatedAndRole]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
