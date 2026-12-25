import logging
import gradio as gr
from agent import run_agent
logging.basicConfig(level=logging.INFO)

def chat(message, history, consent):
    try:
        return run_agent(message, history, mode='twin', consent=consent)
    except Exception:
        return 'The service is temporarily unavailable. Please try again later.'

demo = gr.ChatInterface(fn=chat, title='My Digital Twin', description='AI representative, not the actual person. Messages are processed by an AI provider. Do not share sensitive information.', additional_inputs=[gr.Checkbox(label='I agree to forward my contact details or unanswered question to the owner when requested', value=False)])
if __name__ == '__main__':
    demo.launch()
