#!/usr/bin/env python3
"""
Pipeline Estratégico do SGE Bravo! -> Tidy Data para o Dashboard
Cálculo de Score de Vulnerabilidade ($S_v$) e mapeamento tático para a rede de Triunfo.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import sys

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

def carregar_dados_consolidados():
    """Carrega, consolida e padroniza os dados (2024 e 2025) em formato Tidy"""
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
    
    dados_todos = []
    
    def padronizar_colunas(df):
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
        if 'Data_Nascimento' in df.columns and df['Data_Nascimento'].dtype == 'object':
            df['Data_Nascimento'] = pd.to_datetime(df['Data_Nascimento'], errors='coerce')
        if 'Data_Matricula' in df.columns and df['Data_Matricula'].dtype == 'object':
            df['Data_Matricula'] = pd.to_datetime(df['Data_Matricula'], errors='coerce')
        return df

    # Carregar conjuntos
    for arquivo, escola in {**arquivos_2025, **arquivos_2024}.items():
        try:
            df = pd.read_excel(DATA_DIR / arquivo)
            df = padronizar_colunas(df)
            df['Escola'] = escola
            df['Ano_Origem'] = 2025 if escola in arquivos_2025.values() else 2024
            dados_todos.append(df)
        except Exception:
            pass
            
    df_raw = pd.concat(dados_todos, ignore_index=True)
    
    # 1. Manter apenas Ativos (Tidy Data base)
    sit_ativas = ['Aprovado', 'Reprovado', 'Em andamento', 'Matriculado', 'Aprovado1']
    df_tidy = df_raw[df_raw['Situacao'].isin(sit_ativas) | df_raw['Situacao'].isna()].copy()
    
    # 2. Saneamento nominal (De-duplicação INEP)
    df_tidy = df_tidy.drop_duplicates(subset=['Nome_Aluno', 'Data_Nascimento'], keep='first')
    
    return processar_features(df_tidy)

def processar_features(df):
    """Enriquece os dados com Etapa, Educação Especial e Análises Temáticas"""
    
    def extrair_etapa(turma):
        t = str(turma).upper()
        if 'AEE' in t: return 'Educação Especial (AEE)'
        elif 'CRECHE' in t or 'BERÇÁRIO' in t or 'PRE' in t or 'PRÉ' in t: return 'Educação Infantil'
        elif '1º' in t or '2º' in t or '3º' in t or '4º' in t or '5º' in t: return 'Anos Iniciais'
        elif '6º' in t or '7º' in t or '8º' in t or '9º' in t: return 'Anos Finais'
        return 'Outros'
        
    df['Etapa_Ensino'] = df['Turma'].apply(extrair_etapa)
    
    # Mapear se a Turma indica Educação Especial (Para Financiamento do FUNDEB duplo)
    df['Eh_Ed_Especial'] = df['Turma'].astype(str).str.contains('AEE|Especial|ΑΕΕ', case=False, na=False)
    
    # CÁLCULO DE VULNERABILIDADE ($S_v$) -> Foco no 9º Ano
    def idade_ideal_inep(turma):
        t = str(turma).upper()
        if '1º' in t: return 6
        elif '2º' in t: return 7
        elif '3º' in t: return 8
        elif '4º' in t: return 9
        elif '5º' in t: return 10
        elif '6º' in t: return 11
        elif '7º' in t: return 12
        elif '8º' in t: return 13
        elif '9º' in t: return 14
        return None
        
    df['Idade_Ideal'] = df['Turma'].apply(idade_ideal_inep)
    
    # D_i = Distorção Idade-Série (Anos de atraso)
    df['D_i'] = np.where(pd.notna(df['Idade_Ideal']) & pd.notna(df['Idade']), 
                         df['Idade'] - df['Idade_Ideal'], 0)
    df['D_i'] = df['D_i'].clip(lower=0) # Sem atraso negativo
    
    # T_m = Tempo de Matrícula (Matrículas Tardias marcam maior volatilidade)
    # Assumindo que quem entrou depois de Março ganha peso de risco.
    df['Mes_Matricula'] = df['Data_Matricula'].dt.month
    df['T_m'] = np.where(df['Mes_Matricula'] > 3, df['Mes_Matricula'] - 3, 0)
    df['T_m'] = df['T_m'].fillna(0) # Se nulo, ignora pra não inflar falso positivo
    
    # Score S_v (Pesos: 70% cronológico, 30% transiência na época do ano)
    w1, w2 = 0.7, 0.3
    df['S_v'] = (df['D_i'] * w1) + (df['T_m'] * w2)
    
    # Categorização Padrão Ouro para o Dashboard
    def r_evasao(row):
        # 9o Ano com D_i >= 2 já é um farol vermelho severo
        if '9º' in str(row['Turma']) and row['S_v'] >= 1.4: # equivale a D_i=2
            return 'Risco Alarmante'
        elif '9º' in str(row['Turma']) and row['S_v'] >= 0.7:
            return 'Atenção'
        return 'Regular'
        
    df['Alerta_9_Ano'] = df.apply(r_evasao, axis=1)
    
    # Marcação Creche -> 1º Ano
    def transicao_creche(turma):
        t = str(turma).upper()
        if 'PRE II' in t or 'PRÉ II' in t or '5 ANOS' in t:
            return 'Concluinte Base (Vai ao 1º Ano)'
        return 'Gargalo Normal'
    
    df['Perfil_Creche'] = df['Turma'].apply(transicao_creche)
    
    return df

if __name__ == '__main__':
    df_tidy = carregar_dados_consolidados()
    # Sanity checks
    print(f"Total Tidy: {len(df_tidy)}")
    print(df_tidy[['Nome_Aluno', 'Turma', 'S_v']].head(10))
    # Para DEBUG do score
    print("\nAlunos com Risco Alarmante no 9º ano:")
    print(df_tidy[df_tidy['Alerta_9_Ano'] == 'Risco Alarmante'][['Nome_Aluno', 'Turma', 'Idade', 'S_v']])
