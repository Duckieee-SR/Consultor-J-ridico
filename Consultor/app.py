import streamlit as st
import sys
import re
from pathlib import Path
from fpdf import FPDF

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.rag.retriever import search_with_references
from src.agents.advisor import generate_advice, generate_detailed_report
from src.agents.factchecker import factcheck_argument

# --- NOVA FUNÇÃO PARA GERAR PDF ELEGANTE ---
def gerar_pdf(md_text: str) -> bytes:
    """Gera um PDF limpo, formatado e sem erros de acentuação."""
    pdf = FPDF()
    pdf.add_page()
    
    # Margens (esquerda, topo, direita)
    pdf.set_margins(20, 20, 20)
    
    # Configurar fonte (Arial do Windows suporta acentos perfeitamente)
    # Nota: Se estiveres em Mac/Linux, podes mudar o caminho para "/System/Library/Fonts/Supplemental/Arial.ttf"
    try:
        pdf.add_font("Arial", "", "C:\\Windows\\Fonts\\arial.ttf")
        pdf.add_font("Arial", "B", "C:\\Windows\\Fonts\\arialbd.ttf")
    except Exception:
        # Fallback caso não encontre a Arial
        pass

    # Cores base
    cor_primaria = (20, 50, 90) # Azul escuro
    cor_texto = (40, 40, 40)    # Cinza escuro

    # Adicionar Título Principal no PDF (Ignoramos o '#' do Markdown)
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(*cor_primaria)
    pdf.cell(0, 10, "Relatório de Análise Jurídica Laboral", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)

    # Processar o Markdown linha a linha
    linhas = md_text.split('\n')
    for linha in linhas:
        linha = linha.strip()
        if not linha:
            continue

        # Ignorar o título inicial que o LLM possa ter gerado (para não duplicar)
        if linha.startswith('# ') or "RELATÓRIO JURÍDICO" in linha.upper():
            continue

        # Títulos de Secção (Ex: **1. Sumário Executivo** ou ## 1. Sumário)
        if linha.startswith('## ') or linha.startswith('**') or re.match(r'^#+\s*\d+\.', linha):
            texto_limpo = linha.replace('**', '').replace('## ', '').replace('# ', '')
            pdf.ln(5)
            pdf.set_font("Arial", "B", 13)
            pdf.set_text_color(*cor_primaria)
            pdf.multi_cell(0, 8, texto_limpo, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)

        # Listas (Ex: - Facto 1 ou * Facto 1)
        elif linha.startswith('- ') or linha.startswith('* '):
            texto_limpo = linha[2:].replace('**', '')
            pdf.set_font("Arial", "", 11)
            pdf.set_text_color(*cor_texto)
            
            # Indentar o bullet point
            pdf.set_x(25)
            pdf.multi_cell(0, 6, f"•  {texto_limpo}", new_x="LMARGIN", new_y="NEXT")

        # Texto normal
        else:
            texto_limpo = linha.replace('**', '')
            pdf.set_font("Arial", "", 11)
            pdf.set_text_color(*cor_texto)
            pdf.multi_cell(0, 6, texto_limpo, align="J", new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)

    # Rodapé de Aviso Legal na última página
    pdf.ln(10)
    pdf.set_font("Arial", "B", 9)
    pdf.set_text_color(150, 0, 0) # Vermelho
    pdf.cell(0, 5, "AVISO: Este documento foi gerado por Inteligência Artificial e não substitui o parecer de um Advogado.", align="C")

    return bytes(pdf.output())


# --- CONFIGURAÇÃO DA PÁGINA STREAMLIT ---
st.set_page_config(page_title="Consultor Jurídico Laboral", page_icon="⚖️", layout="centered")

if "advice" not in st.session_state:
    st.session_state.advice = None
if "fc_report" not in st.session_state:
    st.session_state.fc_report = None
if "detailed_report" not in st.session_state:
    st.session_state.detailed_report = None
if "law_context" not in st.session_state:
    st.session_state.law_context = None

with st.sidebar:
    st.header("⚠️ Aviso Legal")
    st.warning(
        "Esta ferramenta é apenas para fins informativos e **NÃO CONSTITUI ACONSELHAMENTO JURÍDICO**. "
        "A informação fornecida não substitui a consulta de um advogado ou solicitador qualificado."
    )
    
    st.header("🔒 Privacidade")
    st.success(
        "A sua privacidade é a nossa prioridade. **Nenhuma informação é guardada.** "
        "Os seus dados são processados em memória e apagados assim que fecha a página."
    )
    
    if st.button("🧹 Limpar e Nova Consulta"):
        st.session_state.clear()
        st.rerun()

st.title("⚖️ Consultor Jurídico Laboral")
st.markdown("Descreva a sua situação laboral e descubra os seus direitos, de forma simples e rápida.")

with st.form("consulta_form"):
    user_query = st.text_area(
        "Descreva o seu caso:",
        height=200,
        placeholder="""Por favor, seja o mais explícito possível. Inclua detalhes como:
- Tipo de contrato (sem termo, a termo certo, etc.) e antiguidade.
- O que aconteceu (despedimento, horas extra não pagas, assédio, etc.).
- Datas importantes e se tem provas (e-mails, testemunhas).
- O que gostaria de saber ou alcançar.""",
    )
    submit_button = st.form_submit_button("Analisar Caso")

if submit_button and user_query.strip():
    st.session_state.advice = None
    st.session_state.fc_report = None
    st.session_state.detailed_report = None
    
    with st.spinner("🔍 A analisar a legislação aplicável..."):
        hits = search_with_references(user_query, k=8, max_nos=15)
        st.session_state.law_context = "\n\n".join(f"[{h['artigo']}]\n{h['texto']}" for h in hits)
        st.session_state.advice = generate_advice(user_query, st.session_state.law_context)
        st.session_state.fc_report = factcheck_argument(st.session_state.advice, label="conselho")
        
elif submit_button and not user_query.strip():
    st.error("Por favor, descreva o seu caso antes de submeter.")

if st.session_state.advice:
    advice = st.session_state.advice
    fc_report = st.session_state.fc_report
    
    st.divider()
    st.subheader("📋 Resumo da Análise")
    
    cor_viabilidade = {"Alta": "green", "Média": "orange", "Baixa": "red"}.get(advice.get("viabilidade"), "gray")
    st.markdown(f"**Viabilidade de Ação:** :{cor_viabilidade}[{advice.get('viabilidade')}]")
    
    st.info(f"**Situação:** {advice.get('resumo_situacao')}")
    
    st.markdown("### ⚖️ Análise Legal")
    st.write(advice.get("analise_legal"))
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### ✅ Prós de Avançar")
        for pro in advice.get("pros_avancar", []):
            st.markdown(f"- {pro}")
    with col2:
        st.markdown("### ⚠️ Contras / Riscos")
        for contra in advice.get("contras_avancar", []):
            st.markdown(f"- {contra}")
            
    st.markdown("### 💡 Recomendação")
    st.success(advice.get("recomendacao_advogado"))
    
    with st.expander("🔍 Ver Detalhes da Verificação de Factos (Fact-Checker)"):
        st.write(fc_report["resumo"])
        if fc_report["invalidos"]:
            for inv in fc_report["invalidos"]:
                st.error(f"Alerta: {inv['artigo']} - {inv['problema']} (Severidade: {inv['severidade']})")
        else:
            st.success("Todas as citações legais são válidas.")
    
    st.divider()
    
    st.subheader("📄 Precisa de levar isto a um Advogado?")
    st.write("Podemos redigir um relatório formal e detalhado do seu caso para facilitar a comunicação com um profissional.")
    
    if st.button("Gerar Relatório para Advogado"):
        with st.spinner("📝 A redigir o relatório e a desenhar o PDF..."):
            st.session_state.detailed_report = generate_detailed_report(
                user_query, 
                advice, 
                st.session_state.law_context
            )
    
    if st.session_state.detailed_report:
        st.markdown("### Pré-visualização do Relatório")
        st.markdown(st.session_state.detailed_report)
        
        pdf_bytes = gerar_pdf(st.session_state.detailed_report)
        
        st.download_button(
            label="⬇️ Descarregar Relatório em PDF",
            data=pdf_bytes,
            file_name="relatorio_caso_laboral.pdf",
            mime="application/pdf",
            type="primary"
        )