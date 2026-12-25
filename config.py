import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
ROOT = Path(__file__).resolve().parent
MODEL_NAME = os.getenv('OPENAI_MODEL', 'gpt-4.1-mini')
MAX_ITERATIONS = 8
