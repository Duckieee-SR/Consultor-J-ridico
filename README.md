# ⚖️ Consultor Jurídico Laboral (Web App)

Esta é uma aplicação web interativa que utiliza Inteligência Artificial para ajudar cidadãos a compreender os seus direitos no âmbito do Direito do Trabalho português. 

O utilizador descreve o seu problema e a aplicação atua como um conselheiro: explica a lei em linguagem simples, avalia a viabilidade do caso, apresenta os prós e contras de avançar com um processo e verifica todas as citações legais para garantir que não há erros (alucinações).

## Como funciona?
1. **Pesquisa Inteligente (GraphRAG):** O sistema lê a descrição do utilizador e procura no Código do Trabalho os artigos exatos que se aplicam àquela situação.
2. **Conselheiro AI:** Um agente de IA lê os artigos encontrados e redige uma resposta empática e em linguagem corrente (sem "juridiquês").
3. **Fact-Checker:** Um segundo agente de IA valida a resposta do primeiro, confirmando se os artigos citados realmente existem e dizem o que foi afirmado.
4. **Relatório para Advogado:** Se o utilizador precisar de ajuda profissional, pode gerar um relatório formal (com o devido jargão jurídico) num ficheiro PDF para levar ao advogado ou sindicato.
5. **Privacidade Total:** Nenhuma informação é guardada em bases de dados. Tudo é processado em memória e apagado quando o utilizador fecha a página.

---

## Pré-requisitos

Antes de começares, precisas de ter:
* **Python 3.12** instalado no teu computador.
* Pelo menos uma **API Key** de um modelo de linguagem (o sistema suporta e faz *fallback* automático entre: **DeepSeek**, **Google Gemini** ou **Groq**).

---

## Guia de Instalação (Como pôr a funcionar)

### 1. Clonar o projeto e criar o ambiente virtual
Abre o teu terminal na pasta do projeto e corre:
```bash
python -m venv venv

# Ativar o ambiente virtual:
# No Windows:
.\venv\Scripts\activate
# No macOS/Linux:
source venv/bin/activate
```

### 2. Instalar as dependências
```bash
pip install -r Requirements.txt
```
(Nota: A primeira vez pode demorar um pouco, pois vai descarregar os modelos de IA que processam a linguagem).

### 3. Configurar as tuas Chaves de API
Cria um ficheiro chamado .env na raiz do projeto e adiciona as tuas chaves:
```
DEEPSEEK_API_KEY="a_tua_chave_aqui"
GEMINI_API_KEY="a_tua_chave_aqui"
GROQ_API_KEY="a_tua_chave_aqui"
```

### 4. Preparar a Base de Dados Jurídica

```bash
python -m src.rag.ingest
```
---

## Como usar a aplicação
Com o ambiente virtual ativado, corre o seguinte comando no terminal:

```bash
streamlit run app.py
```
O teu navegador vai abrir automaticamente com a interface da aplicação .
Basta escreveres a tua dúvida laboral na caixa de texto e clicar em "Analisar Caso".

## Estrutura do Projeto
```
consultor-legal/
├── data/                   # Base de dados do Código do Trabalho e Grafo
├── chroma_db/              # Base de dados vetorial (pesquisa semântica)
├── src/
│   ├── agents/             # Lógica dos Agentes (advisor.py, factchecker.py, base.py)
│   └── rag/                # Motor de busca (parser, retriever, reranker, etc.)
├── app.py                  # Ficheiro principal da interface Web (Streamlit)
├── config.py               # Configurações e caminhos
├── .env                    # As tuas chaves de API (NÃO ENVIAR PARA O GITHUB)
├── .gitignore              # Ficheiros a ignorar no Git
└── Requirements.txt        # Lista de bibliotecas necessárias
```

## ⚠️ <span style="color:red">Aviso Legal</span>

__Esta ferramenta é apenas para fins informativos e <span style="color:red">NÃO CONSTITUI ACONSELHAMENTO JURÍDICO.</span> A informação fornecida não substitui a consulta de um advogado ou solicitador qualificado. A lei está em constante mudança e a sua situação específica pode exigir uma análise personalizada.__
