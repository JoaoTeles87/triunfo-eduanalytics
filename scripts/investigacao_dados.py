#!/usr/bin/env python3
"""
Investigação Detalhada dos Dados
Identificar problemas de qualidade nos dados do SGE Bravo!
"""

import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

def investigar_arquivo(arquivo):
    """Investiga problemas em um arquivo específico"""
    print(f"\n🔍 INVESTIGANDO: {arquivo}")
    print("=" * 60)
    
    try:
        df = pd.read_excel(arquivo)
        print(f"📊 Dimensões: {df.shape[0]} linhas x {df.shape[1]} colunas")
        print(f"📋 Colunas: {list(df.columns)}")
        
        # Padronizar nomes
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
        
        # Análise de idades
        print(f"\n📈 ANÁLISE DE IDADES:")
        if 'Idade' in df.columns:
            idades = df['Idade'].dropna()
            print(f"  Idade mínima: {idades.min()}")
            print(f"  Idade máxima: {idades.max()}")
            print(f"  Idade média: {idades.mean():.1f}")
            print(f"  Idades únicas: {sorted(idades.unique())}")
            
            # Identificar idades anômalas
            idades_anomalas = idades[idades > 25]
            if len(idades_anomalas) > 0:
                print(f"  🚨 IDADES ANÔMALAS (>25 anos): {len(idades_anomalas)}")
                for idade in sorted(idades_anomalas.unique()):
                    qtd = len(idades_anomalas[idades_anomalas == idade])
                    print(f"    - {idade} anos: {qtd} alunos")
        
        # Análise de turmas
        print(f"\n📚 ANÁLISE DE TURMAS:")
        if 'Turma' in df.columns:
            turmas = df['Turma'].value_counts()
            print(f"  Total de turmas: {len(turmas)}")
            print("  Turmas encontradas:")
            for turma, qtd in turmas.head(10).items():
                print(f"    - {turma}: {qtd} alunos")
        
        # Análise de datas de nascimento
        print(f"\n📅 ANÁLISE DE DATAS DE NASCIMENTO:")
        if 'Data_Nascimento' in df.columns:
            # Tentar converter datas
            if df['Data_Nascimento'].dtype == 'object':
                df['Data_Nascimento'] = pd.to_datetime(df['Data_Nascimento'], errors='coerce')
            
            datas_validas = df['Data_Nascimento'].dropna()
            if len(datas_validas) > 0:
                print(f"  Data mais antiga: {datas_validas.min()}")
                print(f"  Data mais recente: {datas_validas.max()}")
                
                # Calcular idade baseada na data de nascimento
                hoje = datetime.now()
                df['Idade_Calculada'] = ((hoje - df['Data_Nascimento']).dt.days / 365.25).round(1)
                
                # Comparar idade informada vs calculada
                if 'Idade' in df.columns:
                    df_comp = df[['Nome_Aluno', 'Idade', 'Idade_Calculada', 'Data_Nascimento']].dropna()
                    df_comp['Diferenca'] = abs(df_comp['Idade'] - df_comp['Idade_Calculada'])
                    
                    diferencas_grandes = df_comp[df_comp['Diferenca'] > 2]
                    if len(diferencas_grandes) > 0:
                        print(f"  🚨 INCONSISTÊNCIAS IDADE vs DATA NASCIMENTO: {len(diferencas_grandes)}")
                        print("  Exemplos:")
                        for _, row in diferencas_grandes.head(5).iterrows():
                            print(f"    - {row['Nome_Aluno'][:30]:<30} | Informada: {row['Idade']:>3} | Calculada: {row['Idade_Calculada']:>5.1f} | Diferença: {row['Diferenca']:>4.1f}")
            else:
                print("  ❌ Nenhuma data de nascimento válida encontrada")
        
        # Análise de situações
        print(f"\n📋 ANÁLISE DE SITUAÇÕES:")
        if 'Situacao' in df.columns:
            situacoes = df['Situacao'].value_counts()
            print("  Situações encontradas:")
            for situacao, qtd in situacoes.items():
                print(f"    - {situacao}: {qtd} alunos")
        
        # Casos específicos problemáticos
        print(f"\n🔍 CASOS PROBLEMÁTICOS:")
        
        # Alunos muito velhos
        if 'Idade' in df.columns:
            muito_velhos = df[df['Idade'] > 50]
            if len(muito_velhos) > 0:
                print(f"  👴 ALUNOS >50 ANOS: {len(muito_velhos)}")
                for _, aluno in muito_velhos.head(5).iterrows():
                    print(f"    - {aluno['Nome_Aluno'][:40]:<40} | {aluno['Idade']} anos | {aluno['Turma']}")
        
        # Nomes duplicados
        if 'Nome_Aluno' in df.columns:
            nomes_dup = df['Nome_Aluno'].value_counts()
            nomes_dup = nomes_dup[nomes_dup > 1]
            if len(nomes_dup) > 0:
                print(f"  👥 NOMES DUPLICADOS: {len(nomes_dup)}")
                for nome, qtd in nomes_dup.head(5).items():
                    print(f"    - {nome}: {qtd} ocorrências")
        
        return df
        
    except Exception as e:
        print(f"❌ ERRO ao analisar {arquivo}: {e}")
        return None

def analisar_qualidade_geral():
    """Análise geral da qualidade dos dados"""
    print("🎯 ANÁLISE DE QUALIDADE DOS DADOS - SGE BRAVO!")
    print("=" * 60)
    
    arquivos = [
        'Creche_Ester_2025.xlsx',
        'Emef_Governador_2025.xlsx', 
        'Esc_Antonio_2025.xlsx',
        'Higino_Bezerra_2024.xlsx'
    ]
    
    dados_todos = []
    
    for arquivo in arquivos:
        df = investigar_arquivo(arquivo)
        if df is not None:
            df['Arquivo_Origem'] = arquivo
            dados_todos.append(df)
    
    if dados_todos:
        print(f"\n📊 ANÁLISE CONSOLIDADA")
        print("=" * 60)
        
        df_total = pd.concat(dados_todos, ignore_index=True)
        
        # Padronizar colunas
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
        df_total = df_total.rename(columns=colunas_padrao)
        
        print(f"📈 Total de registros: {len(df_total)}")
        
        # Problemas identificados
        problemas = []
        
        if 'Idade' in df_total.columns:
            idades_anomalas = len(df_total[df_total['Idade'] > 25])
            if idades_anomalas > 0:
                problemas.append(f"🚨 {idades_anomalas} alunos com idade >25 anos")
        
        # Duplicatas
        if 'Nome_Aluno' in df_total.columns and 'Data_Nascimento' in df_total.columns:
            duplicatas = df_total.duplicated(subset=['Nome_Aluno', 'Data_Nascimento']).sum()
            if duplicatas > 0:
                problemas.append(f"👥 {duplicatas} registros duplicados")
        
        # Dados faltantes
        for col in ['Nome_Aluno', 'Idade', 'Turma']:
            if col in df_total.columns:
                faltantes = df_total[col].isna().sum()
                if faltantes > 0:
                    problemas.append(f"❓ {faltantes} registros sem {col}")
        
        print(f"\n🔍 PROBLEMAS IDENTIFICADOS:")
        if problemas:
            for problema in problemas:
                print(f"  {problema}")
        else:
            print("  ✅ Nenhum problema crítico identificado")
        
        # Recomendações
        print(f"\n💡 RECOMENDAÇÕES:")
        print("  1. Verificar alunos com idade >25 anos - podem ser EJA")
        print("  2. Confirmar se turmas estão classificadas corretamente")
        print("  3. Validar datas de nascimento vs idade informada")
        print("  4. Padronizar nomenclatura de turmas entre escolas")
        print("  5. Implementar validação de dados na entrada do SGE")
        
        # Salvar relatório detalhado
        relatorio_detalhado = f"""
RELATÓRIO DE QUALIDADE DOS DADOS - SGE BRAVO!
=============================================
Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}

RESUMO GERAL:
- Total de registros: {len(df_total)}
- Arquivos analisados: {len(arquivos)}
- Problemas identificados: {len(problemas)}

PROBLEMAS ENCONTRADOS:
"""
        for problema in problemas:
            relatorio_detalhado += f"- {problema}\n"
        
        relatorio_detalhado += f"""

DETALHAMENTO POR ARQUIVO:
"""
        
        for arquivo in arquivos:
            dados_arquivo = df_total[df_total['Arquivo_Origem'] == arquivo]
            relatorio_detalhado += f"""
{arquivo}:
- Registros: {len(dados_arquivo)}
- Idades: {dados_arquivo['Idade'].min():.0f} a {dados_arquivo['Idade'].max():.0f} anos
- Turmas: {dados_arquivo['Turma'].nunique()} diferentes
"""
        
        with open('relatorio_qualidade_dados.txt', 'w', encoding='utf-8') as f:
            f.write(relatorio_detalhado)
        
        print(f"\n✅ Relatório detalhado salvo em: relatorio_qualidade_dados.txt")

def propor_correcoes():
    """Propõe correções para os problemas identificados"""
    print(f"\n🛠️ PROPOSTAS DE CORREÇÃO:")
    print("=" * 40)
    
    print("1. RECLASSIFICAÇÃO DE ALUNOS EJA:")
    print("   - Alunos >18 anos devem ser reclassificados para EJA")
    print("   - Isso corrigirá a distorção idade-série")
    
    print("\n2. PADRONIZAÇÃO DE TURMAS:")
    print("   - Unificar nomenclatura: '1º ANO A', '2º ANO B', etc.")
    print("   - Separar claramente EJA do ensino regular")
    
    print("\n3. VALIDAÇÃO DE DADOS:")
    print("   - Implementar validação idade vs data nascimento")
    print("   - Alertas automáticos para idades anômalas")
    
    print("\n4. LIMPEZA IMEDIATA:")
    print("   - Remover duplicatas")
    print("   - Corrigir classificações de turma")
    print("   - Validar situações dos alunos")

if __name__ == "__main__":
    analisar_qualidade_geral()
    propor_correcoes()