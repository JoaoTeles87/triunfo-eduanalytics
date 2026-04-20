import React, { useState } from 'react';
import {
  TrendingUp,
  Users,
  Baby,
  ShieldAlert,
  School,
  DollarSign,
  CheckCircle2,
  Info,
  ChevronRight
} from 'lucide-react';

function App() {
  const [activeTab, setActiveTab] = useState('ideb');
  const [resgate, setResgate] = useState(30);

  // Dados Finais e Higienizados (Conforme scripts locais)
  const totalBruto = 1052;
  const totalAlunosReais = 816;
  const total9AnoStrategico = 203; // Dado oficial projetado para a rede
  const total9AnoAnalisado = 81;   // Alunos mapeados nesta amostra
  const duplicidadesAtivas = 30;
  const concluintesPre = 103;
  const vacinasBCG = 275;
  const valorFundeb = 5800;

  // Cálculos do Simulador (Usando a base estratégica de 203 alunos)
  const taxaDistorcaoAmostra = 2 / 81; // 2 alunos com 16+ na amostra de 81
  const alunosRiscoCritico = Math.round(taxaDistorcaoAmostra * total9AnoStrategico);
  const alunosSalvos = Math.round(alunosRiscoCritico * (resgate / 100));
  const receitaRetida = alunosSalvos * valorFundeb;

  return (
    <div className="dashboard-container">
      <header>
        <div className="title-section">
          <span className="badge-live">Estratégico • Triunfo/PE</span>
          <h1>EduAnalytics 2026</h1>
          <p style={{ color: 'var(--text-muted)' }}>Diagnóstico Escolar e Gestão de Recursos</p>
        </div>
        <div className="glass-card" style={{ padding: '0.75rem 1.25rem', borderRadius: '1rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div style={{ width: 10, height: 10, background: 'var(--accent-green)', borderRadius: '50%' }}></div>
            <span style={{ fontSize: '0.875rem', fontWeight: 600 }}>SGE BRAVO! ATIVO</span>
          </div>
        </div>
      </header>

      {/* Summary Cards */}
      <div className="stats-grid">
        <div className="glass-card">
          <span className="stat-label">Censo Real (Higienizado)</span>
          <div className="stat-value">{totalAlunosReais}</div>
          <div className="stat-diff diff-positive">
            <CheckCircle2 size={12} style={{ marginRight: 4 }} />
            {duplicidadesAtivas} duplicidades resolvidas
          </div>
        </div>
        <div className="glass-card">
          <span className="stat-label">Concluintes Pré-Escola</span>
          <div className="stat-value">{concluintesPre}</div>
          <p className="stat-diff" style={{ color: 'var(--text-muted)' }}>Meta: Vagas 1º Ano</p>
        </div>
        <div className="glass-card">
          <span className="stat-label">Alunos em Foco (9º Ano)</span>
          <div className="stat-value">{total9AnoStrategico}</div>
          <div className="stat-diff diff-alert">Protetor do IDEB</div>
        </div>
        <div className="glass-card">
          <span className="stat-label">Vacinas BCG (2023-26)</span>
          <div className="stat-value">{vacinasBCG}</div>
          <p className="stat-diff" style={{ color: 'var(--accent-cyan)' }}>Captação Potencial</p>
        </div>
      </div>

      {/* Tabs Navigation */}
      <div className="nav-buttons">
        <button
          className={`nav-btn ${activeTab === 'ideb' ? 'active' : ''}`}
          onClick={() => setActiveTab('ideb')}
        >
          <TrendingUp size={18} style={{ marginRight: 8 }} />
          Painel IDEB 2026
        </button>
        <button
          className={`nav-btn ${activeTab === 'creche' ? 'active' : ''}`}
          onClick={() => setActiveTab('creche')}
        >
          <Baby size={18} style={{ marginRight: 8 }} />
          Dossiê Creches
        </button>
        <button
          className={`nav-btn ${activeTab === 'sala' ? 'active' : ''}`}
          onClick={() => setActiveTab('sala')}
        >
          <School size={18} style={{ marginRight: 8 }} />
          Sala de Situação
        </button>
      </div>

      {/* Main Content Sections */}
      {activeTab === 'ideb' && (
        <div className="section-view">
          <div className="content-row">
            <div className="glass-card">
              <h3>Monitoramento de Evasão (9º Ano)</h3>
              <p style={{ color: 'var(--text-muted)', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
                O fortalecimento da transição para a rede Estadual é a oportunidade estratégica para elevar o IDEB de Triunfo.
              </p>

              <div style={{ marginBottom: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                  <span style={{ fontSize: '0.875rem' }}>Alunos com Distorção Severa (16+ anos)</span>
                  <span style={{ color: 'var(--accent-red)', fontWeight: 700 }}>{alunosRiscoCritico} alunos</span>
                </div>
                <div style={{ height: 8, background: 'rgba(255,255,255,0.1)', borderRadius: 4, overflow: 'hidden' }}>
                  <div style={{ width: '15%', height: '100%', background: 'var(--accent-red)' }}></div>
                </div>
              </div>

              <div className="simulator-box">
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '1rem' }}>
                  <DollarSign size={20} color="var(--accent-green)" />
                  <h4 style={{ color: 'var(--accent-green)' }}>Simulador de Impacto FUNDEB</h4>
                </div>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  Estime o retorno econômico ao reter alunos que hoje estão em risco de abandonarem no 9º ano.
                </p>

                <div className="slider-container">
                  <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '10px' }}>
                    Taxa de Sucesso no Resgate: <strong>{resgate}%</strong>
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="100"
                    value={resgate}
                    onChange={(e) => setResgate(e.target.value)}
                  />
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    <span className="stat-label">Receita Retida Estimada</span>
                    <div style={{ fontSize: '1.5rem', fontWeight: 800, color: 'var(--text-main)' }}>
                      R$ {receitaRetida.toLocaleString('pt-BR')}
                    </div>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <span className="stat-label">Alunos Salvos</span>
                    <div style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--accent-cyan)' }}>
                      {alunosSalvos}
                    </div>
                  </div>
                </div>
              </div>

              <div className="tooltip-box">
                <Info size={14} style={{ marginRight: 4, verticalAlign: 'middle' }} />
                Análise baseada em {total9AnoAnalisado} alunos mapeados para uma projeção total de {total9AnoStrategico} na rede.
              </div>
            </div>

            <div className="glass-card">
              <h3>Fatores de Risco IDEB</h3>
              <ul style={{ listStyle: 'none', marginTop: '1rem' }}>
                {[
                  { title: 'Distorção Idade-Série', risk: 'Atenção', color: '#ff9900' },
                  { title: 'Transição Pós-9º Ano', risk: 'Oportunidade', color: 'var(--accent-cyan)' },
                  { title: 'Continuidade de Fluxo', risk: 'Monitorado', color: 'var(--accent-green)' }
                ].map((item, idx) => (
                  <li key={idx} style={{ padding: '1rem 0', borderBottom: '1px solid var(--glass-border)', display: 'flex', justifyContent: 'space-between' }}>
                    <span>{item.title}</span>
                    <span style={{ color: item.color, fontWeight: 700 }}>{item.risk}</span>
                  </li>
                ))}
              </ul>
              <button className="nav-btn" style={{ width: '100%', marginTop: '1.5rem', background: 'rgba(255,255,255,0.05)' }}>
                Ver Lista Nominal Protegida
              </button>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'creche' && (
        <div className="section-view">
          <div className="content-row">
            <div className="glass-card">
              <h3>Dossiê Juntos pela Educação</h3>
              <p style={{ color: 'var(--text-muted)', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
                O programa estadual exige prova técnica de demanda. O volume de vacinas vs. as matrículas reais é a chave para liberar verbas de construção.
              </p>

              <div className="chart-container-mini">
                <div className="chart-bar-group">
                  <div className="bar-visual" style={{ height: '100%', background: 'rgba(0, 242, 255, 0.4)', border: '1px solid var(--accent-cyan)' }}></div>
                  <span className="bar-label">Vacinas BCG<br /><strong>275</strong></span>
                </div>
                <div className="chart-bar-group">
                  <div className="bar-visual" style={{ height: '37%', background: 'rgba(0, 255, 136, 0.4)', border: '1px solid var(--accent-green)' }}></div>
                  <span className="bar-label">Concluintes<br /><strong>103</strong></span>
                </div>
                <div className="chart-bar-group">
                  <div className="bar-visual" style={{ height: '31%', background: 'rgba(255, 255, 255, 0.1)', border: '1px solid #fff' }}></div>
                  <span className="bar-label">Creche Ester<br /><strong>85</strong></span>
                </div>
              </div>

              <div className="simulator-box" style={{ marginTop: '2.5rem', borderColor: 'var(--accent-green)' }}>
                <h4 style={{ color: 'var(--accent-green)', marginBottom: '0.5rem' }}>Gap de Captação Identificado</h4>
                <p style={{ fontSize: '1.1rem' }}>
                  Triunfo tem <strong>172 potenciais vagas</strong> não atendidas se comparado ao saldo vacinal. Isso é a "Prova Real" para novos prédios.
                </p>
              </div>
            </div>

            <div className="glass-card">
              <h3>Plano de Ação: Creches</h3>
              <div style={{ marginTop: '1rem' }}>
                <div style={{ marginBottom: '1.5rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <CheckCircle2 color="var(--accent-green)" size={18} />
                    <span style={{ fontWeight: 600 }}>Saneamento de Cadastro (Feito)</span>
                  </div>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginLeft: '26px' }}>
                    10% de duplicidade removida. Alunos reais identificados.
                  </p>
                </div>
                <div style={{ marginBottom: '1.5rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <ShieldAlert color="#ff9900" size={18} />
                    <span style={{ fontWeight: 600 }}>Alerta de Transição 2026</span>
                  </div>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginLeft: '26px' }}>
                    Confirmar salas para 103 novos alunos de 1º ano.
                  </p>
                </div>
                <div style={{ marginBottom: '1.5rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <ChevronRight color="var(--accent-cyan)" size={18} />
                    <span style={{ fontWeight: 600 }}>Solicitação Juntos pela Ed.</span>
                  </div>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginLeft: '26px' }}>
                    Usar relatório de vacinas BCG para pleitear 2 novas salas.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'sala' && (
        <div className="section-view">
          <div className="glass-card">
            <h3>Sala de Situação: Rede Municipal</h3>
            <table className="data-table" style={{ marginTop: '1rem' }}>
              <thead>
                <tr>
                  <th>Escola</th>
                  <th>Alunos Ativos</th>
                  <th>Qualidade Cadastro</th>
                  <th>Status Fluxo</th>
                </tr>
              </thead>
              <tbody>
                {[
                  { name: 'Emef Governador', students: 245, quality: '98%', status: 'Regular' },
                  { name: 'Escola Antonio', students: 184, quality: '95%', status: 'Atenção' },
                  { name: 'Creche Ester', students: 85, quality: '100%', status: 'Crítico (Vagas)' },
                  { name: 'Higino Bezerra', students: 302, quality: '97%', status: 'Regular' }
                ].map((item, idx) => (
                  <tr key={idx}>
                    <td style={{ fontWeight: 600 }}>{item.name}</td>
                    <td>{item.students}</td>
                    <td style={{ color: 'var(--accent-green)' }}>{item.quality}</td>
                    <td>
                      <span style={{
                        padding: '2px 8px',
                        borderRadius: '4px',
                        fontSize: '0.7rem',
                        background: item.status.includes('Crítico') ? 'rgba(255, 77, 77, 0.2)' : 'rgba(0, 242, 255, 0.1)',
                        color: item.status.includes('Crítico') ? 'var(--accent-red)' : 'var(--accent-cyan)'
                      }}>
                        {item.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            <div style={{ marginTop: '2rem', padding: '1rem', border: '1px solid var(--glass-border)', borderRadius: '0.75rem', background: 'rgba(255,255,255,0.02)' }}>
              <h4 style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>Aviso de Privacidade (LGPD)</h4>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                Nomes de alunos individuais foram higienizados no dashboard público.
                Exemplo de máscara aplicada: <strong>Joana A. (J.A.)</strong>
              </p>
            </div>
          </div>
        </div>
      )}

      <footer style={{ marginTop: '4rem', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.8rem' }}>
        EduAnalytics System © 2026 | Desenvolvido para a Secretaria de Educação de Triunfo/PE
      </footer>
    </div>
  );
}

export default App;
