import unittest
from unittest.mock import Mock
from types import SimpleNamespace as NS
from tools import calculate, execute_tool, get_time
from agent import run_agent

def call(name,args,id):
    return NS(id=id,function=NS(name=name,arguments=args))
def response(calls=None,content=None):
    return NS(choices=[NS(message=NS(tool_calls=calls,content=content))])

class Tests(unittest.TestCase):
    def test_math(self):
        self.assertEqual(calculate('2+3*4'),14)
        self.assertEqual(calculate('-(2+3)'),-5)
    def test_reject(self):
        for expr in ['__import__("os")','2**100','True','[1]']:
            with self.assertRaises(ValueError): calculate(expr)
    def test_unknown(self):
        self.assertIn('Error',execute_tool('unknown',{}))
    def test_time(self):
        self.assertIn('T',get_time('Africa/Cairo'))
    def test_loop(self):
        client=Mock()
        client.chat.completions.create.side_effect=[response([call('calculate','{"expression":"2+3"}','a'),call('calculate','{"expression":"1/0"}','b')]),response(content='done')]
        self.assertEqual(run_agent('test',client=client),'done')
        messages=client.chat.completions.create.call_args.kwargs['messages']
        self.assertEqual(messages[-2]['tool_call_id'],'a')
        self.assertEqual(messages[-1]['tool_call_id'],'b')
        self.assertIn('Error',messages[-1]['content'])
    def test_guard(self):
        client=Mock()
        client.chat.completions.create.return_value=response([call('calculate','{}','a')])
        self.assertIn('Maximum',run_agent('test',client=client))
        self.assertEqual(client.chat.completions.create.call_count,8)
    def test_consent(self):
        client=Mock()
        client.chat.completions.create.side_effect=[response([call('record_user_details','{"email":"a@b.com","name":"A"}','a')]),response(content='done')]
        run_agent('test',client=client,mode='twin')
        self.assertIn('unavailable',client.chat.completions.create.call_args.kwargs['messages'][-1]['content'])
if __name__=='__main__': unittest.main()
