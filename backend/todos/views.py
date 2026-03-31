from rest_framework import viewsets, permissions, filters
from rest_framework.response import Response
from .models import Todo, Project, Tag
from .serializers import (
    TodoSerializer, TodoWriteSerializer,
    ProjectSerializer, ProjectWriteSerializer,
    TagSerializer
)


class TodoViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'due_date', 'priority']
    ordering = ['-created_at']

    def get_queryset(self):
        qs = Todo.objects.filter(user=self.request.user).select_related('project').prefetch_related('tags')
        # 手动筛选（不依赖 django-filter）
        status = self.request.query_params.get('status')
        priority = self.request.query_params.get('priority')
        project = self.request.query_params.get('project')
        due_before = self.request.query_params.get('due_before')
        if status:
            qs = qs.filter(status=status)
        if priority:
            qs = qs.filter(priority=priority)
        if project:
            qs = qs.filter(project_id=project)
        if due_before:
            qs = qs.filter(due_date__lte=due_before)
        return qs

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return TodoWriteSerializer
        return TodoSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ProjectViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Project.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ProjectWriteSerializer
        return ProjectSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TagViewSet(viewsets.ModelViewSet):
    serializer_class = TagSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Tag.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
