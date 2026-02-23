# DonBroke 🔧

*Um decorator que corrige automaticamente suas funções de webscraping Python quando elas falham, usando Inteligência Artificial*

## 📝 O que ele faz

DonBroke é uma biblioteca Python especializada em **webscraping** que funciona como um "mecânico automático" para suas funções de extração de dados. Quando uma função decorada com `@donbroke` falha durante a execução, a biblioteca automaticamente:

1. 🔍 Captura o erro e o contexto da falha
2. 🤖 Envia para um modelo de IA (Gemini) para análise e correção  
3. ✅ Gera uma versão corrigida da função
4. 🧪 Valida e testa a nova versão
5. ⚡ Executa a função corrigida automaticamente
6. 💾 Opcionalmente, atualiza o arquivo fonte com a versão corrigida

## 🛠 Como funciona

A biblioteca utiliza um padrão de **decorator** que monitora a execução das funções de webscraping. Quando um erro é detectado:

1. **Coleta de contexto**: Captura código fonte, stack trace e o HTML (soup) processado
2. **Análise por IA**: Envia informações para o modelo Gemini incluindo a estrutura HTML
3. **Geração de código**: IA gera versão corrigida baseada no erro e estrutura do site
4. **Validação**: Verifica sintaxe e executa testes básicos com o soup
5. **Aplicação**: Substitui a função defeituosa pela versão corrigida
6. **Retry**: Repete o processo até 5 vezes se necessário

### 🚨 Requisitos Importantes

- **Parâmetro obrigatório**: Sua função **deve** receber um parâmetro `soup` (objeto BeautifulSoup com o HTML)
- **Sites estáticos apenas**: Funciona apenas com sites que **não utilizam JavaScript** para renderização (não funciona com SPAs)
- **HTML pré-processado**: O HTML deve estar já carregado e parseado pelo BeautifulSoup

## 🚀 Boilerplate Mínimo

Para usar o DonBroke, você precisa apenas de **um decorator**:

```python
from donbroke import Donbroke
from models.gemini import Gemini

# Configuração (apenas uma vez)
gemini = Gemini(api_key="sua_api_key_aqui")
donbroke = Donbroke(model=gemini)

# Use em qualquer função de webscraping
@donbroke()
def sua_funcao(soup):  # soup é OBRIGATÓRIO!
    # seu código de extração aqui
    return resultado
```

### Exemplo Prático

```python
import requests
from bs4 import BeautifulSoup

# Função com erro proposital para demonstração
@donbroke(override=True)
def extract_price(soup):  # soup é obrigatório!
    # Busca pela class errada (.price ao invés de .new-price)
    return soup.select_one(".price").text.strip()

# Fazendo scraping de um site estático
url = "https://example-static-site.com"  # Site SEM JavaScript
response = requests.get(url)
soup = BeautifulSoup(response.content, "html.parser")

# O DonBroke detectará o erro e corrigirá automaticamente!
print(extract_price(soup))  # Output: "R$ 199"
```

### ⚠️ Limitações

- **Apenas sites estáticos**: Não funciona com sites que usam JavaScript (React, Vue, Angular)
- **Soup obrigatório**: A função deve sempre receber o parâmetro `soup`
- **HTML pré-carregado**: O HTML deve estar completamente carregado antes da função

## 📦 Ferramentas e Bibliotecas

### Requisitos do Sistema
- **Python**: >=3.12

### Dependências (com versões)
```toml
dependencies = [
    "beautifulsoup4>=4.14.3",      # Parse HTML/XML para webscraping
    "langchain>=1.2.10",           # Framework para LLMs
    "langchain-google-genai>=4.2.1", # Integração com Gemini
    "python-decouple>=3.8",        # Gerência de variáveis de ambiente
    "requests>=2.32.5",            # Requisições HTTP para scraping
]
```

## ⚙️ Configuração

### 1. Variáveis de Ambiente
Crie um arquivo `.env` na raiz do projeto:

```bash
GOOGLE_API_KEY=sua_chave_da_api_gemini
```

### 2. Instalação
```bash
pip install -r requirements.txt
# ou se usando poetry/pipenv
poetry install
```

## 📁 Estrutura do Projeto

```
don_broke/
├── donbroke.py          # Decorator principal
├── example.py           # Exemplo de uso
├── settings.py          # Configurações e env vars
└── models/
    ├── gemini.py        # Implementação do modelo Gemini
    └── generic_model.py # Interface base para modelos
```

## 🎯 Recursos Avançados

### Parâmetros do Decorator

- **`override=True`**: Atualiza o arquivo fonte com a versão corrigida
- **`max_retries=5`**: Número máximo de tentativas de correção
- **`system_prompt`**: Prompt customizado para o modelo de IA

### Exemplo com Configurações Customizadas

```python
donbroke = Donbroke(
    model=gemini,
    max_retries=10,
)

@donbroke(override=True)
def extract_product_data(soup):  # soup sempre obrigatório!
    # código de extração complexo aqui
    title = soup.select_one(".product-title").text.strip()
    price = soup.select_one(".price-value").text.strip()
    return {"title": title, "price": price}
```

## ⚠️ Notas Importantes

- **Custo de API**: Cada correção consome tokens da API do Gemini
- **Segurança**: Tenha cuidado ao usar `override=True` em produção
- **Sites estáticos**: Funciona **APENAS** com sites que não usam JavaScript para renderização
- **Parâmetro soup**: A função decorada **DEVE** receber o parâmetro `soup`
- **Backup**: Sempre faça backup do código antes de usar `override=True`
- **Webscraping ético**: Sempre respeite o robots.txt e termos de uso dos sites

---

*"Porque debuggar é coisa do passado!"* 🚀