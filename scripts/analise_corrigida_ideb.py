#!/usr/bin/env python3
"""
Análise Corrigida - IDEB Triunfo
Correção da definição de distorção idade-série conforme INEP
Distorção = atraso escolar de 2 anos ou mais
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

def carregar_dados():
    """Carrega dados separando por ano (2024 vs 2025)"""
    
    # 1. Configuração de Caminhos (Paths)
    BASE_DIR = Path(__file__).resolve().parent.parent
    DATA_DIR = BASE_DIR / "dados_originais"
    
    arquivos_2025 = {
        'Creche_Ester_2025.xlsx': 'Creche Ester',
        'Emef_Governador_2025.xlsx': 'EMEF Governador', 
        'Esc_Antonio_2025.xlsx': 'Escola Antonio'
    }
    
    arquivos_2024 = {
        'Higino_Bezerra_2024.xlsx': 'Higino Bezerra'
    }
    
    dados_2025 = []
    dados_2024 = []
    
    print("=== CARREGANDO DADOS POR ANO ===")

    # 2. Carregar dados 2025
    print("\n📅 DADOS 2025:")
    for arquivo, escola in arquivos_2025.items():
        caminho_completo = DATA_DIR / arquivo
        try:
            df = pd.read_excel(caminho_completo)
            df = padronizar_colunas(df)
            df['Escola'] = escola
            df['Ano_Dados'] = 2025
            dados_2025.append(df)
            print(f"  ✓ {escola}: {len(df)} registros")
        except Exception as e:
            print(f"  ✗ Erro em {arquivo}: {e}")
            
    # 3. Carregar dados 2024
    print("\n📅 DADOS 2024:")
    for arquivo, escola in arquivos_2024.items():
        caminho_completo = DATA_DIR / arquivo
        try:
            df = pd.read_excel(caminho_completo)
            df = padronizar_colunas(df)
            df['Escola'] = escola
            df['Ano_Dados'] = 2024
            dados_2024.append(df)
            print(f"  ✓ {escola}: {len(df)} registros")
        except Exception as e:
            print(f"  ✗ Erro em {arquivo}: {e}")
    
    # 4. TRANSFORMAR LISTAS EM DATAFRAMES (Onde o erro era gerado)
    # Só aqui os dados deixam de ser listas e passam a ser DataFrames
    df_2025 = pd.concat(dados_2025, ignore_index=True) if dados_2025 else pd.DataFrame()
    df_2024 = pd.concat(dados_2024, ignore_index=True) if dados_2024 else pd.DataFrame()
    
    return df_2025, df_2024

def padronizar_colunas(df):
    """Padroniza nomes das colunas"""
    colunas_padrao = {
        'N°': 'Numero', 'Nº': 'Numero', '№': 'Numero',
        'Cód. Aluno': 'Cod_Aluno',
        'Aluno': 'Nome_Aluno',
        'Dt. nascimento': 'Data_Nascimento',
        'Sexo': 'Sexo',
        'Idade': 'Idade',
        'Data da matricula': 'Data_Matricula',
        'Turma': 'Turma',
        'Situação': 'Situacao'
    }
    
    df = df.rename(columns=colunas_padrao)
    
    # Tratar datas problemáticas
    if 'Data_Nascimento' in df.columns:
        if df['Data_Nascimento'].dtype == 'object':
            df['Data_Nascimento'] = pd.to_datetime(df['Data_Nascimento'], errors='coerce')
    
    return df

def calcular_idade_esperada_inep(serie):
    """
    Calcula idade esperada conforme critério INEP
    Distorção = atraso de 2 anos ou mais
    """
    idades_esperadas_inep = {
        '1º Ano': 6,   # Idade ideal: 6 anos, distorção: 8+ anos
        '2º Ano': 7,   # Idade ideal: 7 anos, distorção: 9+ anos  
        '3º Ano': 8,   # Idade ideal: 8 anos, distorção: 10+ anos
        '4º Ano': 9,   # Idade ideal: 9 anos, distorção: 11+ anos
        '5º Ano': 10,  # Idade ideal: 10 anos, distorção: 12+ anos
        '6º Ano': 11,  # Idade ideal: 11 anos, distorção: 13+ anos
        '7º Ano': 12,  # Idade ideal: 12 anos, distorção: 14+ anos
        '8º Ano': 13,  # Idade ideal: 13 anos, distorção: 15+ anos
        '9º Ano': 14,  # Idade ideal: 14 anos, distorção: 16+ anos
        'Creche': 3,   # Não se aplica distorção
        'Pré-escola': 5  # Não se aplica distorção
    }
    return idades_esperadas_inep.get(serie, None)

def extrair_serie_padrao(turma):
    """Extrai série da turma de forma padronizada"""
    if pd.isna(turma):
        return 'Não informado'
    
    turma = str(turma).upper()
    
    # Mapeamento mais preciso
    if 'CRECHE' in turma or 'BERÇÁRIO' in turma:
        return 'Creche'
    elif 'PRE' in turma or 'PRÉ' in turma:
        return 'Pré-escola'
    elif '1º' in turma or '1°' in turma or 'PRIMEIRO' in turma:
        return '1º Ano'
    elif '2º' in turma or '2°' in turma or 'SEGUNDO' in turma:
        return '2º Ano'
    elif '3º' in turma or '3°' in turma or 'TERCEIRO' in turma:
        return '3º Ano'
    elif '4º' in turma or '4°' in turma or 'QUARTO' in turma:
        return '4º Ano'
    elif '5º' in turma or '5°' in turma or 'QUINTO' in turma:
        return '5º Ano'
    elif '6º' in turma or '6°' in turma or 'SEXTO' in turma:
        return '6º Ano'
    elif '7º' in turma or '7°' in turma or 'SÉTIMO' in turma:
        return '7º Ano'
    elif '8º' in turma or '8°' in turma or 'OITAVO' in turma:
        return '8º Ano'
    elif '9º' in turma or '9°' in turma or 'NONO' in turma:
        return '9º Ano'
    else:
        return 'Outros'

def analisar_distorcao_inep(df, ano_dados):
    """
    Analisa distorção idade-série conforme critério INEP
    Distorção = atraso escolar de 2 anos ou mais
    """
    print(f"\n=== ANÁLISE DISTORÇÃO IDADE-SÉRIE (CRITÉRIO INEP) - {ano_dados} ===")
    
    # Filtrar apenas alunos ativos
    situacoes_ativas = ['Aprovado', 'Reprovado', 'Em andamento', 'Matriculado', 'Aprovado1']
    df_ativos = df[df['Situacao'].isin(situacoes_ativas) | df['Situacao'].isna()].copy()
    
    # Extrair série
    df_ativos['Serie'] = df_ativos['Turma'].apply(extrair_serie_padrao)
    
    # Calcular distorção apenas para séries do ensino fundamental
    series_fundamentais = ['1º Ano', '2º Ano', '3º Ano', '4º Ano', '5º Ano', 
                          '6º Ano', '7º Ano', '8º Ano', '9º Ano']
    
    df_fundamental = df_ativos[df_ativos['Serie'].isin(series_fundamentais)].copy()
    
    if len(df_fundamental) == 0:
        print("❌ Nenhum aluno do ensino fundamental encontrado")
        return pd.DataFrame()
    
    # Calcular idade esperada e distorção
    df_fundamental['Idade_Esperada'] = df_fundamental['Serie'].apply(calcular_idade_esperada_inep)
    df_fundamental['Idade_Limite_Distorcao'] = df_fundamental['Idade_Esperada'] + 2
    df_fundamental['Distorcao_INEP'] = df_fundamental['Idade'] >= df_fundamental['Idade_Limite_Distorcao']
    
    # Análise geral
    total_fundamental = len(df_fundamental)
    total_distorcao = len(df_fundamental[df_fundamental['Distorcao_INEP'] == True])
    taxa_distorcao_geral = (total_distorcao / total_fundamental * 100) if total_fundamental > 0 else 0
    
    print(f"📊 RESUMO GERAL ({ano_dados}):")
    print(f"  Total alunos ensino fundamental: {total_fundamental}")
    print(f"  Alunos com distorção (2+ anos atraso): {total_distorcao}")
    print(f"  Taxa de distorção INEP: {taxa_distorcao_geral:.1f}%")
    
    # Análise por série
    print(f"\n📋 DISTORÇÃO POR SÉRIE ({ano_dados}):")
    print("Série      | Total | Distorção | Taxa  | Idade Limite | Justificativa")
    print("-" * 75)
    
    distorcao_serie = {}
    for serie in series_fundamentais:
        dados_serie = df_fundamental[df_fundamental['Serie'] == serie]
        if len(dados_serie) > 0:
            total_serie = len(dados_serie)
            distorcao_serie_count = len(dados_serie[dados_serie['Distorcao_INEP'] == True])
            taxa_serie = (distorcao_serie_count / total_serie * 100) if total_serie > 0 else 0
            idade_limite = dados_serie['Idade_Limite_Distorcao'].iloc[0]
            
            # Justificativa
            if distorcao_serie_count > 0:
                idades_distorcao = dados_serie[dados_serie['Distorcao_INEP'] == True]['Idade'].tolist()
                idade_min = min(idades_distorcao)
                idade_max = max(idades_distorcao)
                justificativa = f"Alunos {idade_min}-{idade_max} anos (limite: {idade_limite-1})"
            else:
                justificativa = "Sem distorção"
            
            print(f"{serie:<10} | {total_serie:>5} | {distorcao_serie_count:>9} | {taxa_serie:>4.1f}% | {idade_limite:>11} | {justificativa}")
            
            distorcao_serie[serie] = {
                'total': total_serie,
                'distorcao': distorcao_serie_count,
                'taxa': taxa_serie,
                'idade_limite': idade_limite
            }
    
    # Análise por escola
    print(f"\n🏫 DISTORÇÃO POR ESCOLA ({ano_dados}):")
    for escola in df_fundamental['Escola'].unique():
        dados_escola = df_fundamental[df_fundamental['Escola'] == escola]
        total_escola = len(dados_escola)
        distorcao_escola = len(dados_escola[dados_escola['Distorcao_INEP'] == True])
        taxa_escola = (distorcao_escola / total_escola * 100) if total_escola > 0 else 0
        
        print(f"  {escola}: {distorcao_escola}/{total_escola} ({taxa_escola:.1f}%)")
    
    # Casos específicos de distorção
    casos_distorcao = df_fundamental[df_fundamental['Distorcao_INEP'] == True]
    if len(casos_distorcao) > 0:
        print(f"\n🔍 CASOS DE DISTORÇÃO DETALHADOS ({ano_dados}):")
        for _, caso in casos_distorcao.head(10).iterrows():
            atraso = caso['Idade'] - caso['Idade_Esperada']
            print(f"  • {caso['Nome_Aluno'][:30]:<30} | {caso['Serie']:<8} | {caso['Idade']} anos | Atraso: {atraso} anos | {caso['Escola']}")
    
    return df_fundamental

def comparar_com_qedu(distorcao_calculada):
    """Compara resultados com dados do QEdu"""
    print("\n=== COMPARAÇÃO COM DADOS QEDU ===")
    
    dados_qedu = {
        '1º ano': 0.5,
        '2º ano': 0.0,
        '3º ano': 1.1,
        '4º ano': 1.1,
        '5º ano': 0.9,
        'Anos iniciais (média)': 0.7
    }
    
    print("📊 COMPARATIVO:")
    print("Série      | QEdu 2025 | Nossa Análise | Diferença")
    print("-" * 50)
    
    mapeamento_series = {
        '1º Ano': '1º ano',
        '2º Ano': '2º ano', 
        '3º Ano': '3º ano',
        '4º Ano': '4º ano',
        '5º Ano': '5º ano'
    }
    
    for nossa_serie, qedu_serie in mapeamento_series.items():
        if nossa_serie in distorcao_calculada:
            nossa_taxa = distorcao_calculada[nossa_serie]['taxa']
            qedu_taxa = dados_qedu[qedu_serie]
            diferenca = nossa_taxa - qedu_taxa
            
            print(f"{nossa_serie:<10} | {qedu_taxa:>8.1f}% | {nossa_taxa:>12.1f}% | {diferenca:>+8.1f}%")

def analisar_casos_extremos(df):
    """Analisa casos com idades muito altas que podem ser EJA"""
    print("\n=== ANÁLISE DE CASOS EXTREMOS ===")
    
    # Casos com idade muito alta (provavelmente EJA mal classificado)
    casos_extremos = df[df['Idade'] > 18].copy()
    
    if len(casos_extremos) > 0:
        print(f"🚨 CASOS EXTREMOS ENCONTRADOS: {len(casos_extremos)}")
        print("Estes casos podem estar mal classificados e deveriam ser EJA:")
        print()
        
        for _, caso in casos_extremos.head(10).iterrows():
            print(f"  • {caso['Nome_Aluno'][:40]:<40} | {caso['Idade']} anos | {caso['Turma']:<20} | {caso['Escola']}")
        
        print(f"\n💡 RECOMENDAÇÃO:")
        print(f"  - Reclassificar {len(casos_extremos)} alunos para EJA")
        print(f"  - Isso reduziria significativamente a taxa de distorção")
        
        # Recalcular sem casos extremos
        df_sem_extremos = df[df['Idade'] <= 18].copy()
        if len(df_sem_extremos) > 0:
            series_fundamentais = ['1º Ano', '2º Ano', '3º Ano', '4º Ano', '5º Ano', 
                                  '6º Ano', '7º Ano', '8º Ano', '9º Ano']
            df_fund_sem_extremos = df_sem_extremos[df_sem_extremos['Serie'].isin(series_fundamentais)]
            
            if len(df_fund_sem_extremos) > 0:
                df_fund_sem_extremos['Idade_Esperada'] = df_fund_sem_extremos['Serie'].apply(calcular_idade_esperada_inep)
                df_fund_sem_extremos['Distorcao_INEP'] = df_fund_sem_extremos['Idade'] >= (df_fund_sem_extremos['Idade_Esperada'] + 2)
                
                total_sem_extremos = len(df_fund_sem_extremos)
                distorcao_sem_extremos = len(df_fund_sem_extremos[df_fund_sem_extremos['Distorcao_INEP'] == True])
                taxa_sem_extremos = (distorcao_sem_extremos / total_sem_extremos * 100) if total_sem_extremos > 0 else 0
                
                print(f"\n📊 TAXA CORRIGIDA (sem casos extremos):")
                print(f"  Taxa de distorção: {taxa_sem_extremos:.1f}%")
    else:
        print("✅ Nenhum caso extremo encontrado")

def main():
    """Função principal com análise corrigida"""
    print("🎓 ANÁLISE CORRIGIDA - DISTORÇÃO IDADE-SÉRIE INEP")
    print("=" * 60)
    print("Critério INEP: Distorção = atraso escolar de 2 anos ou mais")
    print("=" * 60)
    
    # Carregar dados separados por ano
    df_2025, df_2024 = carregar_dados()
    
    distorcao_2025 = {}
    distorcao_2024 = {}
    
    # Analisar dados 2025
    if not df_2025.empty:
        print(f"\n📅 Análise dos dados 2025 ({len(df_2025)} registros)")
        df_2025_limpo = df_2025.drop_duplicates(subset=['Nome_Aluno', 'Data_Nascimento'], keep='first')
        print(f"Após remoção de duplicatas: {len(df_2025_limpo)} registros")
        
        df_fund_2025 = analisar_distorcao_inep(df_2025_limpo, 2025)
        if not df_fund_2025.empty:
            analisar_casos_extremos(df_fund_2025)
            
            # Calcular distorção por série para comparação
            series_fundamentais = ['1º Ano', '2º Ano', '3º Ano', '4º Ano', '5º Ano']
            for serie in series_fundamentais:
                dados_serie = df_fund_2025[df_fund_2025['Serie'] == serie]
                if len(dados_serie) > 0:
                    total = len(dados_serie)
                    distorcao = len(dados_serie[dados_serie['Distorcao_INEP'] == True])
                    taxa = (distorcao / total * 100) if total > 0 else 0
                    distorcao_2025[serie] = {'total': total, 'distorcao': distorcao, 'taxa': taxa}
    
    # Analisar dados 2024
    if not df_2024.empty:
        print(f"\n📅 Análise dos dados 2024 ({len(df_2024)} registros)")
        df_2024_limpo = df_2024.drop_duplicates(subset=['Nome_Aluno', 'Data_Nascimento'], keep='first')
        print(f"Após remoção de duplicatas: {len(df_2024_limpo)} registros")
        
        df_fund_2024 = analisar_distorcao_inep(df_2024_limpo, 2024)
        if not df_fund_2024.empty:
            analisar_casos_extremos(df_fund_2024)
    
    # Comparar com QEdu (apenas dados 2025)
    if distorcao_2025:
        comparar_com_qedu(distorcao_2025)
    
    print("\n" + "=" * 60)
    print("✅ ANÁLISE CORRIGIDA CONCLUÍDA")
    print("📋 Critério INEP aplicado corretamente")
    print("🎯 Dados comparáveis com QEdu")
    print("=" * 60)

if __name__ == "__main__":
    main()