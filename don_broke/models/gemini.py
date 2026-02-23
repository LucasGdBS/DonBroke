from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from models.generic_model import GenericModel

class Gemini(GenericModel):
    def __init__(self, system_prompt=None, api_key:str=None, model_name="gemini-2.5-flash"):
        self.model = ChatGoogleGenerativeAI(
            model=model_name, 
            temperature=0.7, 
            max_output_tokens=4096, 
            api_key=api_key
        )
        self.system_prompt = system_prompt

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
        # TODO: improve this prompt to be more specific and guide the model to fix the code based on the error and the static site content
        prompt = f'The code is:\n{code}\n\nThe static soup: {context}\n\nPlease fix the code to solve this error: {error}'

        return self.generate_response(prompt)
        
