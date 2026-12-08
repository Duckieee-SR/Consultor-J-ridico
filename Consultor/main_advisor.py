import sys
import json
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import DATA_DIR, BASE_DIR
from src.rag.retriever import search_with_references
from src.agents.advisor import generate_advice
from src.agents.factchecker import factcheck_argument

def obter_duvida(file_path: Path) -> str:
    """Lê a dúvida do ficheiro. Aborta se não existir."""
    if not file_path.exists():
        print(f"❌ ERRO: Ficheiro '{file_path.name}' não encontrado na raiz do projeto.")
        print(f"   Por favor, cria o ficheiro e insere lá a tua dúvida laboral.")
        sys.exit(1)
    
    texto = file_path.read_text(encoding="utf-8").strip()
    if not texto:
        print(f"❌ ERRO: O ficheiro '{file_path.name}' está vazio.")
        sys.exit(1)
        
    return texto

def main():
    parser = argparse.ArgumentParser(description="Tribunal LLM - Consultor Jurídico Laboral")
    parser.add_argument("--file", type=str, default="Duvida.txt", help="Ficheiro de texto com a dúvida do utilizador")
    args = parser.parse_args()

    caminho_duvida = BASE_DIR / args.file
    user_query = obter_duvida(caminho_duvida)

    print("=" * 60)
    print(" CONSULTOR JURÍDICO LABORAL - INFORMAÇÃO ")
    print("=" * 60)
    print(f"📄 Dúvida carregada de: {caminho_duvida.name}\n")

    # 1. RAG: Recuperar os artigos relevantes
    hits = search_with_references(user_query, k=8, max_nos=15)
    law_context = "\n\n".join(f"[{h['artigo']}]\n{h['texto']}" for h in hits)

    # 2. Consultor: Gerar o conselho
    advice = generate_advice(user_query, law_context)

    # 3. Fact-Checker: Validar as citações do Consultor
    print("\n🔍 [Fact-Checker] A verificar a fiabilidade das citações legais...")
    # O factcheck_argument espera um dicionário. Passamos o nosso advice.
    fc_report = factcheck_argument(advice, label="conselho")

    # 4. Apresentar ao Utilizador
    print("\n" + "=" * 60)
    print(" RESPOSTA DO CONSULTOR ")
    print("=" * 60)
    
    print(f"\n📌 RESUMO DA SITUAÇÃO:\n{advice.get('resumo_situacao')}")
    print(f"\n⚖️ ANÁLISE LEGAL:\n{advice.get('analise_legal')}")
    
    print(f"\n📊 VIABILIDADE: {advice.get('viabilidade')}")
    
    print("\n✅ PRÓS DE AVANÇAR:")
    for pro in advice.get('pros_avancar', []):
        print(f"  + {pro}")
        
    print("\n⚠️ CONTRAS / RISCOS:")
    for contra in advice.get('contras_avancar', []):
        print(f"  - {contra}")
        
    print(f"\n💡 RECOMENDAÇÃO:\n{advice.get('recomendacao_advogado')}")

    print("\n" + "=" * 60)
    print(" ⚠️ AVISO LEGAL ")
    print("=" * 60)
    print("Esta é uma ferramenta de informação automática e NÃO CONSTITUI ACONSELHAMENTO JURÍDICO.")
    print("A informação fornecida não substitui a consulta de um advogado ou solicitador qualificado.")
    print("A lei está em constante mudança e a sua situação específica pode exigir uma análise personalizada.")
    print("Procure sempre um profissional de direito antes de tomar qualquer decisão.")

    # 5. Mostrar os resultados do Fact-Checker
    print("\n" + "=" * 60)
    print(" 🔍 VERIFICAÇÃO DE FACTOS (FACT-CHECKER) ")
    print("=" * 60)
    print(fc_report['resumo'])
    for invalido in fc_report['invalidos']:
        print(f" ⚠️  {invalido['artigo']} (severidade {invalido['severidade']}): {invalido['problema']}")

    # 6. Gravar resultados
    DATA_DIR.mkdir(exist_ok=True)
    out_path = DATA_DIR / "conselho_juridico.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({
            "duvida_utilizador": user_query,
            "conselho_gerado": advice,
            "factcheck_report": fc_report
        }, f, ensure_ascii=False, indent=2)
    print(f"\n💾 Registo completo gravado em: {out_path}")

if __name__ == "__main__":
    main()