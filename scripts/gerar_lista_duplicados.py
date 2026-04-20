import pandas as pd
from pathlib import Path
import sys

# Corrige encoding no windows para o terminal
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Configurações
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "dados_originais"
OUTPUT_FILE = BASE_DIR / "ALUNOS_DUPLICADOS_IDENTIFICADOS.csv"

def identificar_duplicados():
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
                # Carrega o Excel
                df = pd.read_excel(caminho)
                df = df.rename(columns=colunas_padrao)
                df['Escola_Origem'] = escola
                
                # Conversão de datas
                if 'Data_Nascimento' in df.columns:
                    df['Data_Nascimento'] = pd.to_datetime(df['Data_Nascimento'], errors='coerce')
                
                # Manter apenas colunas úteis para o relatório
                colunas_uteis = ['Nome_Aluno', 'Data_Nascimento', 'Turma', 'Situacao', 'Escola_Origem']
                df = df[[c for c in colunas_uteis if c in df.columns]]
                
                dados.append(df)
            except Exception as e:
                print(f"Erro ao carregar {arquivo}: {e}")
                
    if not dados:
        print("Nenhum dado encontrado.")
        return
        
    df_raw = pd.concat(dados, ignore_index=True)
    
    # Filtrar Ativos (seguindo a lógica do sistema)
    situacoes_validas = ['Aprovado', 'Reprovado', 'Em andamento', 'Matriculado', 'Aprovado1']
    df_ativos = df_raw[df_raw['Situacao'].isin(situacoes_validas) | df_raw['Situacao'].isna()].copy()
    
    # Identificar duplicados (Nome + Nascimento)
    # keep=False mostra todas as ocorrências das linhas duplicadas
    duplicados = df_ativos[df_ativos.duplicated(subset=['Nome_Aluno', 'Data_Nascimento'], keep=False)].copy()
    
    if duplicados.empty:
        print("Parabéns! Nenhuma duplicidade encontrada nos dados higienizados.")
    else:
        # Ordenar para facilitar a visualização de quem é igual a quem
        duplicados = duplicados.sort_values(by=['Nome_Aluno', 'Data_Nascimento'])
        
        # Salvar
        duplicados.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig', sep=';')
        print(f"✅ Sucesso! {len(duplicados)} registros duplicados identificados.")
        print(f"📁 Arquivo gerado: {OUTPUT_FILE}")

if __name__ == "__main__":
    identificar_duplicados()
