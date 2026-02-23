from langchain_google_genai import ChatGoogleGenerativeAI
from models.generic_model import GenericModel

class Gemini(GenericModel):
    def __init__(self, system_prompt:str=None, api_key:str=None, model_name="gemini-2.5-flash"):
        self.model = ChatGoogleGenerativeAI(
            model=model_name, 
            temperature=0.7, 
            max_output_tokens=4096, 
            api_key=api_key
        )
        self.system_prompt = system_prompt
