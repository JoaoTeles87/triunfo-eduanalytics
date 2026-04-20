import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path
import os
import sys

# Corrige encoding no windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Adicionando o diretório ao path para importar o pipeline
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from scripts.pipeline_estrategico import carregar_dados_consolidados

# Configuração da Página
st.set_page_config(page_title="EduAnalytics Triunfo", page_icon="📈", layout="wide")

@st.cache_data
def carregar_dados_cacheados():
    return carregar_dados_consolidados()

def mascarar_nome(nome):
    if pd.isna(nome): return "Indefinido"
    partes = str(nome).split()
    if len(partes) > 1:
        return f"{partes[0]} {partes[-1][:1]}."
    return f"{str(nome)[:4]}..."

# Estilo Customizado e Cabeçalho
st.markdown("""
<style>
.stApp {background-color: #f8f9fa;}
.metric-container {background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);}
</style>
""", unsafe_allow_html=True)

col1, col2 = st.columns([0.8, 0.2])
with col1:
    st.title("📊 Centro de Inteligência: Educação Triunfo")
    st.markdown("**Simulador Estratégico de Impacto e Controle de Indicadores** (Apoiado no SGE Bravo)")
with col2:
    st.image("https://cdn-icons-png.flaticon.com/512/3135/3135686.png", width=60) # Ícone neutro de analytics

# Sidebar - Controle Global
st.sidebar.header("⚙️ Configurações e Filtros")
modo_privacidade = st.sidebar.checkbox("🔒 Modo de Privacidade (Ocultar Nomes)", value=True)

try:
    df = carregar_dados_cacheados()
except Exception as e:
    st.error(f"Erro ao carregar dados: {e}")
    st.stop()

# Painel de Educação Especial (Sidebar)
st.sidebar.markdown("---")
st.sidebar.markdown("### ❤️ Inclusão e Equidade (AEE)")
df_especial = df[df['Eh_Ed_Especial'] == True]
total_especial = len(df_especial)
st.sidebar.metric("Alunos Ed. Especial (Duplo FUNDEB)", f"{total_especial} alunos", help="Recebem repasse dobrado ou fatorado por peso diferenciado no FUNDEB.")
if total_especial > 0:
    st.sidebar.success("Os registros AEE foram higienizados e separados taticamente do censo comum.", icon="✅")

if modo_privacidade:
    # Máscara garantindo privacidade de alunos nas tabelas demonstradas publicamente
    df['Nome_Aluno'] = df['Nome_Aluno'].apply(mascarar_nome)

# Criando as Tabs de Funcionalidade
tab1, tab2 = st.tabs(["🚀 Risco de Evasão (9º Ano) & FUNDEB", "🍼 Afunilamento e Transição de Creche"])

# ==========================================
# TAB 1: Risco de Evasão (9º Ano) e IDEB
# ==========================================
with tab1:
    st.markdown("### Monitoramento Focado: 9º Ano -> Ensino Médio")
    st.info("O Score de Vunerabilidade S\_v considera a **Distorção Cronológica** com peso maior, e o **Tempo de Matrícula Tardia**.")
    df_9 = df[df['Turma'].astype(str).str.contains('9º|NONO', case=False, na=False)].copy()
    
    colA, colB = st.columns([0.4, 0.6])
    
    with colA:
        # SIMULADOR FUNDEB
        st.markdown("#### 💰 Simulador de Retenção FUNDEB")
        st.write("Cada aluno retido no sistema em vez de evadir representa, em média anual, um incremento de receitas e qualidade.")
        valor_base_fundeb = 5800 # Exemplo de valor base por aluno (hipótese para visualização)
        
        # Alunos com risco > 0
        df_risco = df_9[df_9['S_v'] > 0]
        alunos_risco_total = len(df_risco)
        
        st.metric("Total de Alunos em Risco Mapeados (9º Ano)", f"{alunos_risco_total} alunos")
        
        sucesso_resgate = st.slider("Percentual de Resgate Eficaz (%)", min_value=0, max_value=100, value=30, step=10, 
                                    help="Simule o impacto de um programa de mentoria focado nestes alunos.")
        
        alunos_salvos = int(alunos_risco_total * (sucesso_resgate / 100))
        receita_retida = alunos_salvos * valor_base_fundeb
        
        st.success(f"**Impacto Projetado Estimado (Ex. FUNDEB)**: Mín. R$ {receita_retida:,.2f}".replace(',','_').replace('.',',').replace('_','.'))
        st.caption("Nota: Valor base de simulação: R$ 5.800/aluno")

    with colB:
        # TERMÔMETRO DO IDEB (Score Médio de Evasão sendo empurrado)
        st.markdown("#### 🌡️ Termômetro de Vulnerabilidade")
        
        score_atual = df_risco['S_v'].mean() if not df_risco.empty else 0
        # Hipótese de redução visual baseada no resgate
        score_simulado = score_atual * (1 - (sucesso_resgate/100))
        
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = score_simulado,
            title = {'text': "Risco Crítico no Município", 'font': {'size': 18}},
            delta = {'reference': score_atual, 'increasing': {'color': 'red'}, 'decreasing':{'color':'green'}},
            gauge = {
                'axis': {'range': [0, 3], 'tickwidth': 1, 'tickcolor': "darkblue"},
                'bar': {'color': "darkblue"},
                'bgcolor': "white",
                'borderwidth': 2,
                'bordercolor': "gray",
                'steps': [
                    {'range': [0, 0.7], 'color': 'lightgreen'},
                    {'range': [0.7, 1.4], 'color': 'yellow'},
                    {'range': [1.4, 3], 'color': 'crimson'}],
                'threshold': {
                    'line': {'color': "black", 'width': 4},
                    'thickness': 0.75,
                    'value': score_atual}
            }
        ))
        fig_gauge.update_layout(height=300, margin=dict(l=20, r=20, t=30, b=20))
        st.plotly_chart(fig_gauge, use_container_width=True)

    st.markdown("---")
    st.markdown("#### 🚨 Tropa de Intervenção (Lista Tática)")
    st.write("Foque as ações do município nos alunos abaixo. Se eles sofrerem evasão no final do ano em vez de irem à Rede Estadual, a evasão derruba o IDEB de Triunfo.")
    
    st.dataframe(df_9[df_9['S_v'] >= 0.7].sort_values(by='S_v', ascending=False)[
        ['Nome_Aluno', 'Idade', 'S_v', 'Alerta_9_Ano', 'Escola', 'Turma']
    ].reset_index(drop=True), use_container_width=True)


# ==========================================
# TAB 2: Afunilamento e Transição da Creche
# ==========================================
with tab2:
    st.markdown("### Mapeamento do Gargalo: Educação Infantil para 1º Ano")
    st.info("Demonstração da dor de infraestrutura: Quantas crianças batem na porta das EMEFs no próximo ano?")
    
    df_infantil = df[df['Etapa_Ensino'] == 'Educação Infantil'].copy()
    
    if df_infantil.empty:
        st.warning("Sem dados de Educação Infantil neste recorte.")
    else:
        # Gráfico de Pirâmide (Stacked Bar de transição)
        idade_counts = df_infantil.groupby(['Turma', 'Perfil_Creche']).size().reset_index(name='Total')
        
        fig_bar = px.bar(idade_counts, x="Turma", y="Total", color="Perfil_Creche", 
                         title="Onda de Matrículas (Distribuição da Educação Infantil)",
                         color_discrete_map={"Concluinte Base (Vai ao 1º Ano)": "crimson", "Gargalo Normal": "royalblue"},
                         labels={'Turma': 'Identificação da Turma', 'Total': 'Número de Alunos'})
        
        st.plotly_chart(fig_bar, use_container_width=True)
        
        # Info Impacto Direto
        total_concluintes = len(df_infantil[df_infantil['Perfil_Creche'] == 'Concluinte Base (Vai ao 1º Ano)'])
        vagas_simuladas = st.slider("Vagas Disponíveis para o 1º Ano (Simulação de Infraestrutura)", 10, 200, 60, step=10)
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Alunos Concluintes (Pré-Escola/Pré II)", total_concluintes)
        col2.metric("Vagas Disponíveis (Rede Municipal)", vagas_simuladas)
        
        deficit = total_concluintes - vagas_simuladas
        
        if deficit > 0:
            col3.metric("🚨 Escassez Crítica de Vagas", f"-{deficit} alunos (Risco de Inação)")
            st.error(f"O Gargalo Logístico confirmou-se: Faltam **{deficit} vagas** estruturais de 1º ano para absorver os formandos reais do SGE Bravo!. Isso embasa 100% a formulação estratégica com os dados e justifica o pedido à saúde e assistência.")
        else:
            col3.metric("✅ Status Operacional", "Superávit")
            st.success("Existem vagas para ancorar toda a transição, impedindo gargalo de evasão inicial.")

st.sidebar.markdown("---")
st.sidebar.markdown("**EduAnalytics System** \\nDesenvolvido via parcerias estratégicas.")
