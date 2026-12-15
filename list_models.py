"""Run: python list_models.py  -> prints the model IDs your Groq key can use."""
from groq import Groq
from omnimedia import config

for m in sorted(Groq(api_key=config.GROQ_API_KEY).models.list().data, key=lambda m: m.id):
    print(m.id)
