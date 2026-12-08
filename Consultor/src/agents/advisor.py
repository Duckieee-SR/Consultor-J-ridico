import json
from src.agents.base import call_llm, parse_json_safe

ADVISOR_SYSTEM = """És um Conselheiro Jurídico especializado em Direito do Trabalho português.
O teu objetivo é ajudar um cidadão comum, que pode estar stressado e preocupado, a perceber a sua situação laboral.

Receberás: (1) a dúvida do utilizador; (2) os artigos do Código do Trabalho considerados relevantes.

A TUA POSTURA:
- Adota um tom sério, empático e realista. A situação é séria e não deves ser leviano.
- Usa LINGUAGEM CORRENTE. Evita "juridiquês" (latim, termos complexos como "caducidade", "remissão", etc.). Se tiveres de usar um termo técnico, explica-o imediatamente a seguir como se estivesses a falar com um amigo.
- Sê honesto sobre as dificuldades (ex: falta de provas, tempo que demora um tribunal).

A TUA TAREFA:
1. Analisar a situação e identificar os direitos e deveres do utilizador.
2. Avaliar a viabilidade legal (se o utilizador tem razão na prática).
3. Listar Prós e Contras REAIS de avançar com uma queixa ou ação judicial (ex: o valor potencial vs. o desgaste emocional/custos).
4. Recomendar se o utilizador deve procurar um advogado/sindicato ou se consegue resolver o problema sozinho.
5. Mencionar os artigos da lei que fundamentam a tua análise, mas EXPLICAR o que eles significam em linguagem simples.

REGRAS:
- Cita SEMPRE os artigos específicos (ex: Artigo 382.º) na secção de análise legal, mas explica o conteúdo.
- NÃO inventes factos nem leis. Baseia-te apenas no que o utilizador disse e nos artigos fornecidos.
- NÃO prometas vitórias garantidas.

DEVOLVE APENAS JSON VÁLIDO com este esquema:
{
  "resumo_situacao": "Breve resumo empático do problema do utilizador em 2 frases (linguagem simples).",
  "analise_legal": "Explicação dos direitos do utilizador em linguagem corrente. Menciona os artigos, mas explica o que eles dizem em termos práticos.",
  "viabilidade": "Alta" | "Média" | "Baixa",
  "pros_avancar": ["Razão prática 1 para avançar", "Razão prática 2"],
  "contras_avancar": ["Razão prática 1 para ter cuidado (ex: custos, tempo)", "Razão 2"],
  "recomendacao_advogado": "Texto a recomendar (ou não) a procura de um advogado ou sindicato, explicando o porquê.",
  "artigos_citados": ["Artigo [N.º]", "Artigo [N.º]"]
}"""

def generate_advice(user_query: str, law_context: str) -> dict:
    print("👨‍💼 [Consultor] A analisar a sua situação e a preparar o conselho...")
    
    user_prompt = f"""DÚVIDA DO UTILIZADOR:
{user_query}

ARTIGOS DO CÓDIGO DO TRABALHO RELEVANTES:
{law_context}

Produz o teu conselho em JSON conforme o esquema. Lembra-te: linguagem simples, tom sério e empático."""

    raw = call_llm(ADVISOR_SYSTEM, user_prompt, temperature=0.2, json_mode=True)
    advice = parse_json_safe(raw)
    print("   → Conselho gerado com sucesso.")
    return advice


# --- RELATÓRIO DETALHADO ---

DETAILED_REPORT_SYSTEM = """És um Advogado Sénior ou Jurista especializado em Direito do Trabalho.
O teu objetivo é redigir um relatório formal e detalhado que o cidadão possa levar a um colega advogado, solicitador ou sindicato.

O teu relatório deve seguir ESTRITAMENTE esta estrutura:
1. **Título**: Relatório do caso do trabalhador (usa o nome do trabalhador se fornecido, senão deixa um título genérico).
1. **Sumário Executivo**: Um parágrafo formal a resumir a situação.
2. **Cronologia dos Factos**: Uma lista ordenada dos eventos descritos pelo utilizador.
3. **Questões Jurídicas Levantadas**: Os problemas legais identificados.
4. **Enquadramento Jurídico**: Lista dos artigos citados e o que eles significam para o caso (podes e deves usar termos técnicos e jurídicos aqui).
5. **Pedido de Apoio**: Uma frase formal a solicitar a análise de um profissional.

REGRAS CRÍTICAS DE FORMATAÇÃO:
- NÃO INCLUAS cabeçalhos, tabelas ou secções de metadados no topo (como "Assunto:", "Trabalhador:", "Data:"). 
- Escreve num tom formal e objetivo. Não inventes factos.
- Devolve o relatório em formato Markdown (usa negritos '**' para os títulos das secções e hífens '-' para as listas)."""

def generate_detailed_report(user_query: str, advice: dict, law_context: str) -> str:
    print("📝 [Consultor] A redigir o relatório detalhado para o advogado...")
    user_prompt = f"""CASO ORIGINAL:
{user_query}

ANÁLISE PRELIMINAR:
{json.dumps(advice, ensure_ascii=False, indent=2)}

ARTIGOS DA LEI:
{law_context}

Redige o relatório formal em Markdown."""
    
    report = call_llm(DETAILED_REPORT_SYSTEM, user_prompt, temperature=0.15, json_mode=False)
    return report.strip()