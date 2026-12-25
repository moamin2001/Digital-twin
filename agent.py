import json
import logging
from config import ROOT, MODEL_NAME, MAX_ITERATIONS
from tools import FOUNDATION_TOOLS, TWIN_TOOLS, execute_tool

logger = logging.getLogger(__name__)

def run_agent(user_message, history=None, *, mode='foundation', client=None, max_iterations=MAX_ITERATIONS, consent=False):
    if mode not in ('foundation','twin'):
        raise ValueError('Unknown mode')
    if client is None:
        from openai import OpenAI
        client = OpenAI(timeout=30, max_retries=1)
    tools = FOUNDATION_TOOLS if mode == 'foundation' else (TWIN_TOOLS if consent else [])
    allowed = {t['function']['name'] for t in tools}
    prompt = 'Use tools for arithmetic and time. Never invent tool results.'
    if mode == 'twin':
        bio = (ROOT / 'about_me.md').read_text(encoding='utf-8')
        prompt = ('You are an AI digital twin, not the actual person. Answer only from the biography. '
                  'Never invent details. If unknown, say so and offer to forward the question. '
                  'Only forward information with visitor consent. Never forward sensitive information. '
                  'Do not claim a notification was sent unless its result says sent. '
                  f'Visitor forwarding consent: {consent}. Biography:\n{bio}')
    messages = [{'role':'system','content':prompt}]
    for item in (history or [])[-20:]:
        if item.get('role') in ('user','assistant') and isinstance(item.get('content'),str):
            messages.append({'role':item['role'],'content':item['content']})
    messages.append({'role':'user','content':user_message})
    iteration = 0
    while iteration < max_iterations:
        iteration += 1
        kwargs = {'model':MODEL_NAME,'messages':list(messages)}
        if tools:
            kwargs['tools'] = tools
        response = client.chat.completions.create(**kwargs)
        msg = response.choices[0].message
        messages.append(msg)
        if not msg.tool_calls:
            return msg.content or 'No text returned.'
        for call in msg.tool_calls:
            name = call.function.name
            args = None
            try:
                args = json.loads(call.function.arguments)
                result = execute_tool(name,args,allowed)
            except Exception as exc:
                result = f'Error: {type(exc).__name__}: {exc}' if mode == 'foundation' else f'Error: {type(exc).__name__}'
            logger.info('iteration=%s tool=%s arguments=%s result=%s',iteration,name,args if mode=='foundation' else '[redacted]',result if mode=='foundation' else '[redacted]')
            messages.append({'role':'tool','tool_call_id':call.id,'content':json.dumps(result,ensure_ascii=False)})
    return 'Maximum iterations reached; unable to finish.'
