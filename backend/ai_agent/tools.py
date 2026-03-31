import json
from django.conf import settings
from openai import OpenAI
from todos.models import Todo, Project, Tag
from todos.serializers import TodoSerializer


def get_client():
    return OpenAI(
        api_key=settings.OPENAI_API_KEY,
        base_url=settings.OPENAI_BASE_URL,
    )


# ===== Tool Schemas =====
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "createTodo",
            "description": "创建一个新的 Todo 任务",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "任务标题（必填）"},
                    "description": {"type": "string", "description": "任务描述"},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"], "description": "优先级"},
                    "due_date": {"type": "string", "description": "截止日期，格式 YYYY-MM-DD"},
                    "project_name": {"type": "string", "description": "所属项目名称"},
                    "tags": {"type": "array", "items": {"type": "string"}, "description": "标签名称列表"}
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "updateTodo",
            "description": "更新已有的 Todo 任务",
            "parameters": {
                "type": "object",
                "properties": {
                    "todo_id": {"type": "integer", "description": "要更新的任务 ID（必填）"},
                    "title": {"type": "string", "description": "新标题"},
                    "description": {"type": "string", "description": "新描述"},
                    "status": {"type": "string", "enum": ["pending", "in_progress", "done"]},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"]},
                    "due_date": {"type": "string", "description": "截止日期 YYYY-MM-DD，传 null 表示清除"}
                },
                "required": ["todo_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "searchTodos",
            "description": "搜索/检索 Todo 任务列表",
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {"type": "string", "description": "关键词搜索标题或描述"},
                    "status": {"type": "string", "enum": ["pending", "in_progress", "done"]},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"]},
                    "project_name": {"type": "string", "description": "项目名称筛选"},
                    "due_before": {"type": "string", "description": "截止日期早于此日期 YYYY-MM-DD"}
                },
                "required": []
            }
        }
    },
]


# ===== Tool Executors =====
def execute_create_todo(user, args: dict) -> dict:
    project = None
    if args.get('project_name'):
        project, _ = Project.objects.get_or_create(
            user=user, name=args['project_name'],
            defaults={'color': '#d4621a'}
        )

    tag_objs = []
    for tag_name in args.get('tags', []):
        tag, _ = Tag.objects.get_or_create(user=user, name=tag_name)
        tag_objs.append(tag)

    todo = Todo.objects.create(
        user=user,
        title=args['title'],
        description=args.get('description', ''),
        priority=args.get('priority', 'medium'),
        due_date=args.get('due_date') or None,
        project=project,
    )
    if tag_objs:
        todo.tags.set(tag_objs)

    return {'success': True, 'todo': TodoSerializer(todo).data}


def execute_update_todo(user, args: dict) -> dict:
    try:
        todo = Todo.objects.get(id=args['todo_id'], user=user)
    except Todo.DoesNotExist:
        return {'success': False, 'error': f'找不到 ID={args["todo_id"]} 的任务'}

    if 'title' in args:
        todo.title = args['title']
    if 'description' in args:
        todo.description = args['description']
    if 'status' in args:
        todo.status = args['status']
    if 'priority' in args:
        todo.priority = args['priority']
    if 'due_date' in args:
        todo.due_date = args['due_date'] or None
    todo.save()
    return {'success': True, 'todo': TodoSerializer(todo).data}


def execute_search_todos(user, args: dict) -> dict:
    qs = Todo.objects.filter(user=user).select_related('project').prefetch_related('tags')
    if args.get('keyword'):
        from django.db.models import Q
        qs = qs.filter(Q(title__icontains=args['keyword']) | Q(description__icontains=args['keyword']))
    if args.get('status'):
        qs = qs.filter(status=args['status'])
    if args.get('priority'):
        qs = qs.filter(priority=args['priority'])
    if args.get('project_name'):
        qs = qs.filter(project__name__icontains=args['project_name'])
    if args.get('due_before'):
        qs = qs.filter(due_date__lte=args['due_before'])
    return {'success': True, 'todos': TodoSerializer(qs[:20], many=True).data, 'count': qs.count()}


DISPATCH = {
    'createTodo': execute_create_todo,
    'updateTodo': execute_update_todo,
    'searchTodos': execute_search_todos,
}


def dispatch_tool(user, name: str, args: dict) -> str:
    fn = DISPATCH.get(name)
    if not fn:
        return json.dumps({'error': f'未知工具: {name}'}, ensure_ascii=False)
    result = fn(user, args)
    return json.dumps(result, ensure_ascii=False, default=str)
