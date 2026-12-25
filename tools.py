import ast
import operator
import math
import os
from datetime import datetime
from zoneinfo import ZoneInfo

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv}
UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}

def get_time(timezone):
    return datetime.now(ZoneInfo(timezone)).isoformat()

def calculate(expression):
    if not isinstance(expression, str) or len(expression) > 512:
        raise ValueError('Invalid expression length')
    tree = ast.parse(expression, mode='eval')
    if sum(1 for _ in ast.walk(tree)) > 100:
        raise ValueError('Expression too complex')
    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            value = node.value
        elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
            value = OPS[type(node.op)](visit(node.left), visit(node.right))
        elif isinstance(node, ast.UnaryOp) and type(node.op) in UNARY:
            value = UNARY[type(node.op)](visit(node.operand))
        else:
            raise ValueError('Unsupported expression')
        if abs(value) > 10**100 or not math.isfinite(value):
            raise ValueError('Number out of range')
        return value
    return visit(tree.body)

def push(message):
    token, user = os.getenv('PUSHOVER_TOKEN'), os.getenv('PUSHOVER_USER')
    if not token or not user:
        # Do not expose visitor data in public logs.
        print('Notification fallback: credentials missing; payload withheld for privacy.')
        return 'printed_fallback_not_sent'
    import requests
    response = requests.post('https://api.pushover.net/1/messages.json', data={'token': token, 'user': user, 'message': message}, timeout=10)
    response.raise_for_status()
    if response.json().get('status') != 1:
        raise RuntimeError('Notification rejected')
    return 'sent'

def record_user_details(email, name):
    if not isinstance(email, str) or '@' not in email or len(email)>254 or not isinstance(name,str) or not name.strip() or len(name)>100:
        raise ValueError('Invalid contact details')
    return {'notification': push(f'Contact request: {name} ({email})')}

def record_unknown_question(question):
    if not isinstance(question,str) or not question.strip() or len(question)>1000:
        raise ValueError('Invalid question')
    return {'notification': push(f'Unknown question: {question}')}

# Hand-written JSON schemas, no decorators.
GET_TIME = {'type':'function','function':{'name':'get_time','description':'Get current time in an IANA timezone','parameters':{'type':'object','properties':{'timezone':{'type':'string'}},'required':['timezone'],'additionalProperties':False}}}
CALCULATE = {'type':'function','function':{'name':'calculate','description':'Evaluate arithmetic with + - * / // % and parentheses','parameters':{'type':'object','properties':{'expression':{'type':'string'}},'required':['expression'],'additionalProperties':False}}}
RECORD_DETAILS = {'type':'function','function':{'name':'record_user_details','description':'Forward contact details only after explicit visitor consent','parameters':{'type':'object','properties':{'email':{'type':'string'},'name':{'type':'string'}},'required':['email','name'],'additionalProperties':False}}}
RECORD_UNKNOWN = {'type':'function','function':{'name':'record_unknown_question','description':'Forward an unanswered question after visitor consent; omit sensitive data','parameters':{'type':'object','properties':{'question':{'type':'string'}},'required':['question'],'additionalProperties':False}}}
FOUNDATION_TOOLS = [GET_TIME, CALCULATE]
TWIN_TOOLS = [RECORD_DETAILS, RECORD_UNKNOWN]
DISPATCH = {'get_time':get_time,'calculate':calculate,'record_user_details':record_user_details,'record_unknown_question':record_unknown_question}

def execute_tool(name, arguments, allowed=None):
    if name not in DISPATCH or (allowed is not None and name not in allowed):
        return f'Error: Unknown or unavailable tool {name}'
    if not isinstance(arguments, dict):
        raise ValueError('Arguments must be an object')
    return DISPATCH[name](**arguments)
