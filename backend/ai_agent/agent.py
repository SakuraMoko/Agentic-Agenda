import json
import logging
from django.conf import settings
from openai import OpenAI
from .tools import TOOLS, dispatch_tool

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """你是 Agentic Agenda 的 AI 助手，帮助用户管理他们的 Todo 任务。
你可以：
- 创建新任务（createTodo）
- 更新已有任务（updateTodo）
- 搜索/查询任务（searchTodos）

规则：
1. 当用户的意图是创建、更新或搜索任务时，必须调用对应工具。
2. 回复使用中文，简洁友好。
3. 工具调用后，将结果用自然语言告诉用户。
4. 如果是闲聊，直接回答，不必调用工具。
今天日期：{today}
"""


def run_agent_stream(user, user_message: str, history: list):
    """
    流式运行 AI Agent，使用 generator yield 文本块。
    history 格式：[{'role': 'user'/'assistant', 'content': '...'}]
    """
    import datetime
    client = OpenAI(
        api_key=settings.OPENAI_API_KEY,
        base_url=settings.OPENAI_BASE_URL,
    )

    today = datetime.date.today().strftime('%Y-%m-%d')
    messages = [
        {'role': 'system', 'content': SYSTEM_PROMPT.format(today=today)}
    ] + history + [
        {'role': 'user', 'content': user_message}
    ]

    # 第一轮：非流式，检测是否触发 tool call
    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=messages,
        tools=TOOLS,
        tool_choice='auto',
        stream=False,
    )

    msg = response.choices[0].message
    finish_reason = response.choices[0].finish_reason

    logger.info(f'[Agent] finish_reason={finish_reason}, tool_calls={msg.tool_calls}')
    print(f'[Agent] finish_reason={finish_reason}, tool_calls={msg.tool_calls}', flush=True)

    # 如果有工具调用
    if msg.tool_calls:
        tool_results = []
        for tc in msg.tool_calls:
            args = json.loads(tc.function.arguments)
            print(f'[Agent] Calling tool: {tc.function.name}({args})', flush=True)
            result = dispatch_tool(user, tc.function.name, args)
            print(f'[Agent] Tool result: {result}', flush=True)
            tool_results.append({
                'tool_call_id': tc.id,
                'role': 'tool',
                'content': result,
            })
            yield f'[TOOL:{tc.function.name}]\n'

        # 第二轮：用工具结果生成流式回复
        messages.append(msg)
        messages.extend(tool_results)

        stream = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=messages,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta
            if delta.content:
                yield delta.content
    else:
        # 无工具调用：可能模型返回了文本内容（未触发 tool call）
        # 先把已有的文本内容输出
        if msg.content:
            print(f'[Agent] No tool call, direct response: {msg.content[:100]}', flush=True)
            yield msg.content
        else:
            # 回退：重新流式请求（不带 tools）
            stream = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta
                if delta.content:
                    yield delta.content
