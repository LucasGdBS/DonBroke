from abc import abstractmethod, ABC

class GenericModel(ABC):

    def __init__(self, system_prompt=None, api_key=str, model_name="gemini-2.5-flash"):
        pass

    @abstractmethod
    def generate_response(self, prompt):
        pass

    @abstractmethod
    def fix_code(self, static_site_url, code, error):
        pass