from rest_framework import serializers
from .models import Todo, Project, Tag


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'color']


class ProjectSerializer(serializers.ModelSerializer):
    todo_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Project
        fields = ['id', 'name', 'color', 'todo_count']


class ProjectWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['name', 'color']


class TodoSerializer(serializers.ModelSerializer):
    project = ProjectSerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Todo
        fields = [
            'id', 'title', 'description', 'status', 'priority',
            'due_date', 'project', 'tags', 'created_at', 'updated_at'
        ]


class TodoWriteSerializer(serializers.ModelSerializer):
    project = serializers.PrimaryKeyRelatedField(
        queryset=Project.objects.all(), allow_null=True, required=False
    )
    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), many=True, required=False
    )

    class Meta:
        model = Todo
        fields = [
            'title', 'description', 'status', 'priority',
            'due_date', 'project', 'tags'
        ]

    def create(self, validated_data):
        tags = validated_data.pop('tags', [])
        todo = Todo.objects.create(**validated_data)
        if tags:
            todo.tags.set(tags)
        return todo

    def update(self, instance, validated_data):
        tags = validated_data.pop('tags', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if tags is not None:
            instance.tags.set(tags)
        return instance
