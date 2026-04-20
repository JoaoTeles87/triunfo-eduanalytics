#!/usr/bin/env python3
"""
Relatório Consistente de Indicadores para a Secretaria de Educação
Foco Mínimo e Auditável: Concluintes na Creche e Gargalo do 9º Ano
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import sys

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Caminhos
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "dados_originais"
NOME_RELATORIO = BASE_DIR / "documentacao" / "RELATORIO_INDICADORES_SECRETARIA.md"

def carregar_dados_estritos():
    """Carrega dados com lógica cristalina usando apenas as de 2025 fidedignas + 2024 histórico"""
    
    arquivos = {
        'Creche_Ester_2025.xlsx': 'Creche Ester',
        'Emef_Governador_2025.xlsx': 'EMEF Governador', 
        'Esc_Antonio_2025.xlsx': 'Escola Antonio',
        'Higino_Bezerra_2024.xlsx': 'Higino Bezerra'
    }
    
    colunas_padrao = {
        'N°': 'Numero', 'Nº': 'Numero', '№': 'Numero',
        'Cód. Aluno': 'Cod_Aluno',
        'Aluno': 'Nome_Aluno',
        'Dt. nascimento': 'Data_Nascimento',
        'Idade': 'Idade',
        'Turma': 'Turma',
        'Situação': 'Situacao'
    }
    
    dados = []
    
    for arquivo, escola in arquivos.items():
        caminho = DATA_DIR / arquivo
        if caminho.exists():
            try:
                df = pd.read_excel(caminho)
                df = df.rename(columns=colunas_padrao)
                df['Escola'] = escola
                
                # Conversão segura de datas
                if 'Data_Nascimento' in df.columns:
                    df['Data_Nascimento'] = pd.to_datetime(df['Data_Nascimento'], errors='coerce')
                
                dados.append(df)
            except Exception as e:
                print(f"Erro ao carregar {arquivo}: {e}")
                
    if not dados:
        return pd.DataFrame()
        
    df_raw = pd.concat(dados, ignore_index=True)
    
    # Filtro Cristalino 1: Somente ativos
    situacoes_validas = ['Aprovado', 'Reprovado', 'Em andamento', 'Matriculado', 'Aprovado1']
    df_ativos = df_raw[df_raw['Situacao'].isin(situacoes_validas) | df_raw['Situacao'].isna()].copy()
    
    # Filtro Cristalino 2: Deduplicação exata Nome + Idade (data de nascimento)
    df_limpo = df_ativos.drop_duplicates(subset=['Nome_Aluno', 'Data_Nascimento'], keep='first')
    
    return df_limpo

def gerar_relatorio():
    df = carregar_dados_estritos()
    
    if df.empty:
        print("❌ Sem dados para gerar o relatório.")
        return
        
    print(f"✅ Dados Carregados Consistentes: {len(df)} registros únicos de alunos ativos.")

    # -------------------------------------------------------------
    # INDICADOR 1: Concluintes na Creche (Transição)
    # -------------------------------------------------------------
    # Vamos buscar turmas indicando PRÉ II ou 5 Anos (turma final antes do 1º ano)
    filtro_concluintes_creche = df['Turma'].astype(str).str.contains('PRE II|PRÉ II|5 ANOS|5 ANOS', case=False, na=False)
    df_concluintes = df[filtro_concluintes_creche]
    
    qtd_concluintes = len(df_concluintes)
    concluintes_por_escola = df_concluintes.groupby('Escola').size().to_dict()

    # -------------------------------------------------------------
    # INDICADOR 2: Risco de Evasão (9º Ano -> Ensino Médio)
    # -------------------------------------------------------------
    # Vamos focar na tabela exata de idades dos alunos do 9º Ano
    filtro_9_ano = df['Turma'].astype(str).str.contains('9º|NONO', case=False, na=False)
    df_9ano = df[filtro_9_ano].copy()
    
    qtd_9ano = len(df_9ano)
    
    # Tabela de contagem demográfica no 9º Ano
    idades_9ano = df_9ano['Idade'].value_counts().sort_index()
    tabela_idades_md = ""
    total_distorcao_grave = 0  # 16 anos ou mais (2+ anos de atraso para 14 ideal)
    
    for idade, contagem in idades_9ano.items():
        try:
            idade_int = int(idade)
            if idade_int >= 16:
                status = "🔴 Alto Risco (Distorção > 2 Anos)"
                total_distorcao_grave += contagem
            elif idade_int == 15:
                status = "🟡 Atenção (1 Ano de Atraso)"
            else:
                status = "🟢 Fluxo Regular"
                
            tabela_idades_md += f"| {idade_int} anos | {contagem} alunos | {status} |\n"
        except:
            pass

    taxa_grave_9ano = (total_distorcao_grave / qtd_9ano * 100) if qtd_9ano > 0 else 0

    # -------------------------------------------------------------
    # GERAÇÃO DO MARKDOWN
    # -------------------------------------------------------------
    md_content = f"""# 📊 Relatório Executivo de Indicadores Críticos
**Secretaria de Educação de Triunfo/PE**
*Gerado em: {datetime.now().strftime('%d/%m/%Y')}*

Este documento consolida uma radiografia estritamente baseada nos dados saneados do SGE Bravo!, focando em métricas confiáveis prontas para tomada de decisão. O universo analisado conta com **{len(df)} alunos ativos higienizados**.

---

## 🎯 1. Desafio de Logística e Infraestrutura: Transição da Educação Infantil
A métrica a seguir rastreia as crianças que estão presentemente em turmas de conclusão da Pré-Escola e exigirão obrigatoriamente vagas asseguradas no 1º Ano do Ensino Fundamental para o próximo calendário letivo.

* **Total de Concluintes (Pré-Escola final)**: **{qtd_concluintes} alunos**
"""
    for escola, qtd in concluintes_por_escola.items():
        md_content += f"  - {escola}: {qtd} concluintes.\n"
        
    md_content += f"""
> **💡 Visão de Gestão**: 
> Há uma demanda confirmada de **{qtd_concluintes} novas vagas** no Ensino Fundamental originadas do repasse interno. A Secretaria deve cruzar esse volume absoluto com a oferta atual de carteiras no 1º Ano. Caso haja descompasso e a rede retenha uma fila de espera, este é um gargalo de infraestrutura comprovado que prioriza alocação de verbas e justifica a captação de recursos junto aos Fundos FNDE ou planejamento estadual.

---

## 🎯 2. Vulnerabilidade no Estágio Final: Risco de Evasão 9º Ano
A métrica audita nominalmente o gargalo da transição entre Rede Municipal e Estadual. Utiliza o critério INEP (Distorção Idade-Série) sobre as turmas do 9º Ano, sem abstrações, apontando onde ocorre o fenômeno crônico do abismo escolar.

* **Total de Alunos Matriculados no 9º Ano**: **{qtd_9ano} alunos**

### Radiografia Demográfica do 9º Ano
Abaixo está o mapeamento da idade com que o município pretende entregar seus alunos ao Estado. (Atraso cronológico é o principal marcador preditivo de abandono escolar).

| Idade | Volume no SGE | Risco INEP de Evasão |
|-------|--------------|----------------------|
{tabela_idades_md}

> 🚨 **Resumo Crítico de Vazão**: 
> **{total_distorcao_grave} alunos ({taxa_grave_9ano:.1f}%)** do último ano municipal estão em zona de **Extrema Vulnerabilidade** (16+ anos). Este extrato não apenas derruba o IDEB de aprovação presente, como tem chances ínfimas de concluir o Ensino Médio no Estado.
> **Ação Imediata Recomendada**: Intervenção pedagógica em lista nominal nas EMEFs com turmas de 9º Ano para retenção ou encaminhamento monitorado (ex: programa EJA ou formação auxiliar).
"""

    with open(NOME_RELATORIO, "w", encoding="utf-8") as f:
        f.write(md_content)
        
    print(f"✅ Relatório robusto gravado com sucesso em: {NOME_RELATORIO}")

if __name__ == '__main__':
    gerar_relatorio()
