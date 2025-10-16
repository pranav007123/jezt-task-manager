# backend/tasks/serializers.py
from rest_framework import serializers
from .models import Task, Project
from users.models import User

class ProjectSerializer(serializers.ModelSerializer):
    owner_username = serializers.CharField(source='owner.username', read_only=True)

    class Meta:
        model = Project
        fields = ('id', 'name', 'description', 'owner', 'owner_username', 'created_at')
        read_only_fields = ('owner', 'owner_username', 'created_at')

class TaskSerializer(serializers.ModelSerializer):
    assigned_to_username = serializers.CharField(source='assigned_to.username', read_only=True)
    project_name = serializers.CharField(source='project.name', read_only=True)

    class Meta:
        model = Task
        fields = ('id', 'title', 'description', 'project', 'project_name',
                  'assigned_to', 'assigned_to_username', 'created_by', 'deadline', 'status', 'created_at')
        read_only_fields = ('created_by', 'created_at')
