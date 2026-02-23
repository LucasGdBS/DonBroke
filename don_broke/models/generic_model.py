from abc import ABC
from langchain_core.messages import SystemMessage, HumanMessage


class GenericModel(ABC):

    def __init__(self, system_prompt:str=None, api_key:str=None, model_name:str=""):
        self.system_prompt = system_prompt
        self.api_key = api_key
        self.model_name = model_name

    def generate_response(self, prompt):
        messages = []

        if self.system_prompt:
            messages.append(SystemMessage(content=self.system_prompt))

        messages.append(HumanMessage(content=prompt))

        response = self.model.invoke(messages)

        if isinstance(response.content, list):
            return "\n".join(
                block["text"]
                for block in response.content
                if block["type"] == "text"
            )

        return response.content

    def fix_code(self, code, error, context):
        prompt = f"""
The code is:
{code}

The static soup:
{context}

Please fix the code to solve this error:
{error}
"""
        return self.generate_response(prompt)