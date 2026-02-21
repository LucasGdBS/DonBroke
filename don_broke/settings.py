from decouple import config as env

class Settings:
    GOOGLE_API_KEY = env('GOOGLE_API_KEY', cast=str)
