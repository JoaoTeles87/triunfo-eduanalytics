# 📈 EduAnalytics Triunfo - Sistema de Inteligência Educacional

Este repositório contém a **Fase 1.2** da arquitetura de inteligência de dados construída para a Secretaria de Educação de Triunfo/PE. O objetivo principal do projeto é mitigar os gargalos de **Redução da Evasão do 9º Ano** e orientar a **Gestão de Infraestrutura da Transição da Educação Infantil** suportando o planejamento do Fundo de Manutenção e Desenvolvimento da Educação Básica (FUNDEB) e do IDEB.

---

## 🎯 **Visão Geral**

O projeto evoluiu de uma auditoria reativa baseada em extrações primárias (Fase 1.1) para um **Painel de Controle Executivo em Tempo Real** (Fase 1.2). 

A matemática por trás do modelo é inatacável e fundamenta decisões em:
1. **Risco Ponderado de Evasão ($S_v$)**: Ponderamos severamente as idades com alta disparidade da série, multiplicadas pelo nível de "abandono transitório" usando datas de matrícula tardias.
2. **Gargalo de Letramento**: Identifica o fluxo contínuo de crianças graduando a Etapa Pré-Escolar de Creches vs Espaços nas EMEFs, evitando problemas de alocação de infraestrutura no letramento primário.
3. **Tática FUNDEB Duplicado**: Garante a isonomia e registro diferenciado da população de Inclusão e Educação Especial no algoritmo analítico.

---

## 🗂️ **Estrutura Definitiva (Fase 1.2)**

```text
📁 EduAnalytics_Triunfo/
├── 📊 dados_originais/               # Base Tidy (Planilhas Excel do SGE Bravo!)
│   ├── Creche_Ester_2025.xlsx
│   ├── Emef_Governador_2025.xlsx
│   ├── Esc_Antonio_2025.xlsx
│   └── Higino_Bezerra_2024.xlsx
│
├── 🐍 scripts/                       # Motor Matemático Python
│   ├── pipeline_estrategico.py       # Engine de higienização, mapeamento e cálculo do Score ($S_v$).
│   ├── insights_fase1.py             # Impressão do sumário executivo (Rigor Técnico)
│   └── relatorio_secretaria.py       # 💎 NOVO: Gerador do Relatório de Indicadores Críticos
│
├── 📄 documentacao/                  # Registro Institucional
│   ├── INSIGHTS_FASE_1.md            # Sumário consolidado focado no diagnóstico de entrada
│   └── RELATORIO_INDICADORES_SECRETARIA.md # 💎 NOVO: Relatório de base consistente para a Secretária
│
├── 🚀 app_dashboard_secretaria.py    # ✨ Interface Web de Gestão Interativa (Experimental)
└── 📄 README.md                      # Este arquivo
```

---

## 💎 **Relatório de Indicadores Críticos (Fonte de Verdade)**

Para uma apresentação sem ruídos e 100% auditável, utilize o relatório gerado em `documentacao/RELATORIO_INDICADORES_SECRETARIA.md`. Ele foca em dados brutos extraídos diretamente do SGE:
1. **Universo Analisado**: 1.052 registros totais reduzidos a **816 alunos únicos e ativos**.
2. **Saneamento**: **30 duplicidades ativas** identificadas e neutralizadas (Mapeadas no CSV de Duplicados).
3. **Volume de Transição das Creches**: Mapeamento de 103 concluintes reais.
4. **Distorção no 9º Ano**: Identificação de 81 alunos (amostra), com ferramenta de projeção para a rede total (203 alunos).

Para regerar este relatório:
```bash
python scripts/relatorio_secretaria.py
```


---

## 🚀 **Como Executar o Dashboard Web**

A demonstração final voltada à tomada de decisão deve ser feita por meio da **Aplicação Web**. O uso é feito estritamente de maneira sigilosa e offline via sua própria máquina (Localhost).

### Requisitos / Instalação
O projeto utiliza um ambiente Python leve equipado com gerenciamento via `uv`.
```bash
# Instale as dependências analíticas (caso ainda não estejam):
uv pip install streamlit plotly pandas openpyxl
```

### Inicializando o Sistema Executivo
Para acessar o painel web interativo perante a equipe da Secretaria:
```bash
uv run streamlit run app_dashboard_secretaria.py
```
> O seu navegador abrirá automaticamente em `http://localhost:8501`. 

---

## 💡 **Funcionalidades do Painel Interativo**

- **Termômetro do Risco (Gauge Chart)**: Demonstra visualmente à gestão a "situação da caldeira". Se as turmas de 9º Ano estagnarem em intervenção, as agulhas vão pro vermelho.
- **Simulador de Receita Compartilhada**: A gestora pode arrastar um Slider e visualizar *em Reais* ($) a quantia em dinheiro que Triunfo prevê reter no FUNDEB se conseguir garantir a permanência destes alunos sob resgate da evasão ou migração irregular.
- **Bolha Demográfica**: Acompanhe visualmente (em barras transpostas) se a Prefeitura terá vagas de Anos Iniciais suficientes para cobrir as formaturas das Creches no ano que vem.
- **Privacy Mode 🔒**: Função *"One-click Privacy"* embutida para mascarar sobrenomes quando a reunião for aberta e tiver público geral.

---

## 🎓 **Metodologia Analítica INEP**
Os limites da inteligência adotam as estritas orientações federais: O limiar é **atraso escolar >= 2 anos** (Distorção Severa). Aliado às regras demográficas, o Censo Municipal real agora está saneado (**816 alunos únicos**), com foco na eliminação de **fantasmas e duplicidades** (30 casos ativos detectados), pronto para apoiar requisição de cruzamento de dados logísticos (Ex: e-SUS).