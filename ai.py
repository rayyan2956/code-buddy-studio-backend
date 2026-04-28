from fastapi import FastAPI
from pydantic import BaseModel
from langchain.chat_models import init_chat_model
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
import os

import json
load_dotenv()
origins = [
    "*",  # allow all (for development)
]



# API key and n8n webhook URL
api_key = os.getenv("GOOGLE_API_KEY")
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

prompt_template_str = """
You are an expert Python software engineer and AI assistant.

Your task is to explain the following code snippet: **{code}**
you also need to refactor the code 

You must respond **strictly in JSON format**, with **no extra text** outside JSON.

The JSON format must be:

{{
  "language": "<the programming language of the code>",
  "description": "<a concise explanation of what the code does>",
  "improvements": "<specific suggestions to improve the code>"
  "refactored_code": "<the refactored code with improvements applied>"
}}

Always fill all fields. Do not add any comments or markdown outside the JSON.
"""

prompt_template = PromptTemplate.from_template(prompt_template_str)

# Initialize model
model = init_chat_model("gemini-3-flash-preview", model_provider="google_genai", api_key=api_key)


class CodeRequest(BaseModel):
    code: str


def generate_explanation(input_text):
    prompt = prompt_template.format(code=input_text)
    response = model.invoke(prompt)
    print(response.text)

    return json.loads(response.text)


@app.post("/explain-code")
def explain_code(request: CodeRequest):
    explanation = generate_explanation(request.code)
    return {
        "language": explanation["language"],
        "description": explanation["description"],
        "improvements": explanation["improvements"],
        "refactored_code": explanation["refactored_code"]
    }