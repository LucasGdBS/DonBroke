from settings import Settings
from donbroke import Donbroke
from models.gemini import Gemini
from bs4 import BeautifulSoup

settings = Settings()
gemini = Gemini(api_key=settings.GOOGLE_API_KEY)
donbroke = Donbroke(
    model=gemini
)

@donbroke(override=True)
def extract_price(soup):
    return soup.select_one(".price").text.strip()


html = """
<html>
    <body>
        <span class="new-price">R$ 199</span>
    </body>
</html>
"""

soup = BeautifulSoup(html, "html.parser")

print(f"The result is: {extract_price(soup)}")