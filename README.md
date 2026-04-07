# DonBroke 🔧

*Um decorator inteligente que corrige automaticamente suas funções Python quando elas falham, usando Inteligência Artificial*

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)

## 📝 O que ele faz

DonBroke é uma biblioteca Python avançada que funciona como um "mecânico automático inteligente" para suas funções. Quando uma função decorada falha durante a execução, a biblioteca automaticamente:

1. 🔍 **Analisa o erro** e captura o contexto completo da falha
2. 🤖 **Consulta IA especializada** (Gemini) para diagnóstico e correção
3. ✅ **Gera código corrigido** baseado na análise do erro e contexto
4. 🧪 **Valida e testa** rigorosamente a nova implementação
5. ⚡ **Executa automaticamente** a versão corrigida
6. 💾 **Atualiza o código fonte** (opcional) com a versão melhorada

## 🛠 Arquitetura e Funcionamento

### Design Pattern: Decorator + Strategy + Observer

```python
@donbroke(override=True)  # Decorator principal
def extract_data(soup):   # Função monitorada
    return soup.select_one(".data").text.strip()
```

### Fluxo de Execução Inteligente

1. **Monitoramento Contínuo**: O decorator monitora cada execução
2. **Captura Inteligente**: Em caso de erro, coleta:
   - Stack trace completo
   - Código fonte original
   - Contexto de execução (HTML/dados)
   - Metadados da função
3. **Análise por IA**: Modelo avançado analisa o problema e gera solução
4. **Validação Multicamada**:
   - Validação de sintaxe AST
   - Testes de execução
   - Verificação de compatibilidade
5. **Aplicação Segura**: Substitui a implementação com fallback garantido

## 🚀 Configuração

### Configuração Mínima

```python
from donbroke import Donbroke
from models.gemini import Gemini

# Setup do modelo IA
gemini = Gemini(
    api_key="sua_google_api_key",
    model_name="gemini-2.5-flash-lite"
)

# Criação do decorator inteligente
donbroke = Donbroke(
    model=gemini,
    max_retries=5  # Tentativas de correção
)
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

- **Python**: 3.12 (o LangChain não funciona tão bem nas mais recentes)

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

Copie o arquivo `.env.example` em um `.env`

```bash
cp .env.example .env
```

```bash
GOOGLE_API_KEY=sua_chave_da_api_gemini
DEBUG=True (opcional)
MAX_RETRIES=int (opcional)
```

### 2. Instalação

[Instale o uv](https://docs.astral.sh/uv/getting-started/installation/)

```bash

git clone https://github.com/LucasGdBS/DonBroke.git

cd Donbroke

uv sync
uv pip install -e .  # Instala o pacote localmente
# Pode usar o `make setup` para facilitar
```

## 📁 Estrutura do Projeto

```yaml
don_broke/
├── donbroke.py             # Decorator principal
├── exceptions.py           # Excecoes customizadas
├── logging_config.py       # Configuração de logging
├── settings.py             # Configurações e env vars
├── models/ 
│   ├── gemini.py           # Implementação do modelo Gemini
│   └── generic_model.py    # Interface base para modelos
├── examples                # Exemplos de uso
│  └── example.py           # Exemplo pratico
├── prompts/
│   └── scraping_prompt.md  # Prompt template para scraping
├── makefile                # Comandos para facilitar setup
├── tests/
    ├── pages/              # Páginas de teste para simular diferentes layouts
    ├── conftest.py         # Fixtures para os testes
    └── test_cases.py       # Casos de teste para validação do DonBroke

```

## 🎯 Recursos Avançados

### Parâmetros do Decorator

- **`override=True`**: Atualiza o arquivo fonte com a versão corrigida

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

- **Custo de API**: Cada correção consome tokens da API do Modelo
- **Segurança**: Tenha cuidado ao usar `override=True` em produção
- **Sites estáticos**: Funciona **APENAS** com sites que não usam JavaScript para renderização (por enquanto)
- **Parâmetro soup**: A função decorada **DEVE** receber o parâmetro `soup`. Serve como contexto para o modelo poder corrigir a função
- **Backup**: Sempre faça backup do código antes de usar `override=True`
- **Webscraping ético**: Sempre respeite o robots.txt e termos de uso dos sites
- **Código de IA**: Código gerado por IA rodando diretamente na sua máquina sem supervisão é perigoso. Sempre tente utilizar um ambiente sandbox ou docker

---

*"Porque debuggar é coisa do passado! 🚀"*
