"use client";

import { useState, useEffect } from "react";
import { 
  Users, 
  Layers, 
  UserPlus, 
  FileText, 
  AlertCircle, 
  MessageSquare, 
  Check, 
  Search, 
  ChevronRight, 
  Plus, 
  Database,
  RefreshCw,
  TrendingUp,
  Heart
} from "lucide-react";
import { supabase } from "@/lib/supabase";

// Dados de fallback simulando o Seed do Tenant A (Igreja Central)
const MOCK_METRICS = {
  membrosCount: 142,
  celulasCount: 12,
  visitantesCount: 4,
  relatoriosPercent: 92
};

const MOCK_ALERTS = [
  {
    id: "alert-1",
    type: "urgencia",
    title: "Célula sem relatório",
    description: "A Célula Zona Sul liderada por Lucas Santos não enviou o relatório desta semana.",
    actionLabel: "Cobrar Líder",
    phone: "+5511999990002",
    message: "Olá Líder Lucas! Sentimos falta do relatório da Célula Zona Sul desta semana. Consegue nos enviar pelo WhatsApp por favor? Deus abençoe!"
  },
  {
    id: "alert-2",
    type: "acolhimento",
    title: "Visitante aguardando follow-up",
    description: "Vinicius Rosa (Bairro: Butantã) foi cadastrado via WhatsApp e aguarda contato pastoral.",
    actionLabel: "Acolher",
    phone: "+5511999990004",
    message: "Olá Vinicius! Seja muito bem-vindo à nossa igreja. Ficamos muito felizes com seu contato via WhatsApp. Gostaríamos de te convidar para o nosso próximo culto!"
  },
  {
    id: "alert-3",
    type: "atencao",
    title: "Mensagem importante em relatório",
    description: "O relatório de Célula Zona Sul possui observação urgente de oração por enfermidade.",
    actionLabel: "Ver Detalhes",
    phone: "+5511999990002",
    message: "Olá Lucas! Vi no relatório da célula o pedido de oração. Como está a situação? Conte conosco para apoiar!"
  }
];

const MOCK_REPORTS = [
  {
    id: "rep-1",
    celula_nome: "Célula Zona Sul",
    data_reuniao: "2026-06-03",
    presentes: 8,
    visitantes: 2,
    decisoes_fe: 1,
    observacoes: "Reunião maravilhosa, oramos pela cura da irmã Maria."
  },
  {
    id: "rep-2",
    celula_nome: "Célula Zona Norte",
    data_reuniao: "2026-06-02",
    presentes: 12,
    visitantes: 0,
    decisoes_fe: 0,
    observacoes: "Estudo excelente sobre comunhão."
  },
  {
    id: "rep-3",
    celula_nome: "Célula Alphaville",
    data_reuniao: "2026-06-01",
    presentes: 6,
    visitantes: 3,
    decisoes_fe: 2,
    observacoes: "Duas vidas aceitaram a Jesus! Glória a Deus!"
  }
];

const MOCK_VISITORS = [
  { id: "vis-1", nome: "Vinicius Rosa", telefone: "+5511999990004", bairro: "Butantã", status: "pendente" },
  { id: "vis-2", nome: "Ana Paula Melo", telefone: "+5511988887777", bairro: "Pinheiros", status: "em_andamento" }
];

export default function Home() {
  const [loading, setLoading] = useState(false);
  const [usingMock, setUsingMock] = useState(true);
  
  // States do Dashboard
  const [metrics, setMetrics] = useState(MOCK_METRICS);
  const [alerts, setAlerts] = useState(MOCK_ALERTS);
  const [reports, setReports] = useState(MOCK_REPORTS);
  const [visitors, setVisitors] = useState(MOCK_VISITORS);

  // Quick form state
  const [showQuickReport, setShowQuickReport] = useState(false);
  const [selectedCelula, setSelectedCelula] = useState("Célula Zona Sul");
  const [numPresentes, setNumPresentes] = useState(10);
  const [numVisitantes, setNumVisitantes] = useState(1);
  const [numDecisoes, setNumDecisoes] = useState(0);
  const [obs, setObs] = useState("");

  // Tenta conectar ao Supabase remoto real
  async function fetchRealData() {
    setLoading(true);
    try {
      // 1. Busca total de membros
      const { count: membrosCount, error: err1 } = await supabase
        .from("membros")
        .select("*", { count: "exact", head: true });

      // 2. Busca total de células
      const { count: celulasCount, error: err2 } = await supabase
        .from("celulas")
        .select("*", { count: "exact", head: true });

      // 3. Busca visitantes
      const { data: visitantesData, error: err3 } = await supabase
        .from("membros")
        .select("*")
        .eq("tipo_vinculo", "visitante");

      // 4. Busca relatórios de células
      const { data: relatoriosData, error: err4 } = await supabase
        .from("relatorios_celula")
        .select(`
          id,
          data_reuniao,
          presentes,
          visitantes,
          decisoes_fe,
          observacoes,
          celula:celula_id ( nome )
        `)
        .order("data_reuniao", { ascending: false })
        .limit(5);

      if (err1 || err2 || err3 || err4) {
        throw new Error("Erro nas consultas do Supabase");
      }

      setMetrics({
        membrosCount: membrosCount || 142,
        celulasCount: celulasCount || 12,
        visitantesCount: visitantesData?.length || 4,
        relatoriosPercent: 92
      });

      if (visitantesData) {
        setVisitors(
          visitantesData.map((v) => ({
            id: v.id,
            nome: v.nome_completo,
            telefone: v.telefone,
            bairro: v.bairro || "Não informado",
            status: v.status_consolidacao || "pendente"
          }))
        );
      }

      if (relatoriosData) {
        setReports(
          relatoriosData.map((r: any) => ({
            id: r.id,
            celula_nome: r.celula?.nome || "Célula",
            data_reuniao: r.data_reuniao,
            presentes: r.presentes,
            visitantes: r.visitantes,
            decisoes_fe: r.decisoes_fe,
            observacoes: r.observacoes || ""
          }))
        );
      }

      setUsingMock(false);
    } catch (e) {
      console.log("Erro ao conectar no banco remoto. Utilizando dados de fallback locais (Seed).");
      setUsingMock(true);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchRealData();
  }, []);

  // Simulação de cobrar líder / visitante via WhatsApp Link
  function handleActionClick(phone: string, text: string) {
    const cleanPhone = phone.replace(/[^0-9]/g, "");
    const url = `https://wa.me/${cleanPhone}?text=${encodeURIComponent(text)}`;
    window.open(url, "_blank");
  }

  // Permite adicionar novo relatório de célula simulado de forma reativa!
  function handleAddReport(e: React.FormEvent) {
    e.preventDefault();
    const newReport = {
      id: `rep-${Date.now()}`,
      celula_nome: selectedCelula,
      data_reuniao: new Date().toISOString().split("T")[0],
      presentes: Number(numPresentes),
      visitantes: Number(numVisitantes),
      decisoes_fe: Number(numDecisoes),
      observacoes: obs
    };

    setReports([newReport, ...reports]);
    
    // Atualiza estatísticas locais
    setMetrics(prev => ({
      ...prev,
      membrosCount: prev.membrosCount + Number(numPresentes),
      visitantesCount: prev.visitantesCount + Number(numVisitantes)
    }));

    // Fecha modal e limpa
    setShowQuickReport(false);
    setObs("");
    setNumPresentes(10);
    setNumVisitantes(1);
    setNumDecisoes(0);
  }

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans">
      
      {/* HEADER PRINCIPAL */}
      <header className="bg-slate-900 text-white py-4 px-6 md:px-12 flex items-center justify-between border-b border-slate-800 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="bg-blue-600 p-2.5 rounded-xl text-white shadow-md">
            <Layers className="h-5 w-5" />
          </div>
          <div>
            <span className="font-bold tracking-tight text-lg">PastorAI</span>
            <span className="text-slate-400 text-xs block -mt-1 font-medium uppercase tracking-wider">Church OS</span>
          </div>
        </div>

        {/* Informações da Igreja (Tenant Ativo) */}
        <div className="flex items-center gap-4">
          <div className="hidden sm:flex flex-col text-right">
            <span className="text-sm font-semibold text-slate-100">Igreja Central de Teste</span>
            <span className="text-slate-400 text-xs font-medium">Tenant ID: ...0001</span>
          </div>
          <div className="h-10 w-10 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center text-slate-200 font-bold shadow-sm">
            AO
          </div>
        </div>
      </header>

      {/* SUB-HEADER / NOTIFICAÇÃO DE AMBIENTE */}
      <div className="bg-white border-b border-slate-200 py-3 px-6 md:px-12 flex items-center justify-between">
        <div className="flex items-center gap-2">
          {usingMock ? (
            <div className="flex items-center gap-1.5 text-amber-600 bg-amber-50 px-2.5 py-1 rounded-full text-xs font-semibold">
              <Database className="h-3.5 w-3.5" />
              <span>Modo Demonstração (Seed Local Ativo)</span>
            </div>
          ) : (
            <div className="flex items-center gap-1.5 text-emerald-600 bg-emerald-50 px-2.5 py-1 rounded-full text-xs font-semibold">
              <Check className="h-3.5 w-3.5" />
              <span>Conectado ao Supabase Real</span>
            </div>
          )}
        </div>
        <button 
          onClick={fetchRealData} 
          disabled={loading}
          className="flex items-center gap-1.5 text-xs text-slate-500 hover:text-slate-800 transition-colors cursor-pointer bg-slate-100 px-3 py-1.5 rounded-lg border border-slate-200 font-medium disabled:opacity-50"
        >
          <RefreshCw className={`h-3 w-3 ${loading ? 'animate-spin' : ''}`} />
          Recarregar dados
        </button>
      </div>

      <main className="flex-1 max-w-7xl w-full mx-auto p-6 md:p-8 flex flex-col gap-8">
        
        {/* TOP BAR DE MÉTRICAS */}
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          
          <div className="bg-white p-6 rounded-2xl border border-slate-200/60 shadow-sm flex items-center justify-between hover:shadow-md transition-shadow">
            <div className="flex flex-col gap-1">
              <span className="text-slate-400 font-semibold tracking-wider text-xs uppercase">Total de Membros</span>
              <span className="text-3xl font-bold text-slate-900">{metrics.membrosCount}</span>
              <span className="text-slate-500 text-xs flex items-center gap-1 mt-1">
                <TrendingUp className="h-3.5 w-3.5 text-emerald-500" />
                <span>+5 novos este mês</span>
              </span>
            </div>
            <div className="bg-blue-50 p-4 rounded-2xl text-blue-600">
              <Users className="h-6 w-6" />
            </div>
          </div>

          <div className="bg-white p-6 rounded-2xl border border-slate-200/60 shadow-sm flex items-center justify-between hover:shadow-md transition-shadow">
            <div className="flex flex-col gap-1">
              <span className="text-slate-400 font-semibold tracking-wider text-xs uppercase">Células Ativas</span>
              <span className="text-3xl font-bold text-slate-900">{metrics.celulasCount}</span>
              <span className="text-slate-500 text-xs flex items-center gap-1 mt-1">
                <Check className="h-3.5 w-3.5 text-emerald-500" />
                <span>100% com líderes</span>
              </span>
            </div>
            <div className="bg-purple-50 p-4 rounded-2xl text-purple-600">
              <Layers className="h-6 w-6" />
            </div>
          </div>

          <div className="bg-white p-6 rounded-2xl border border-slate-200/60 shadow-sm flex items-center justify-between hover:shadow-md transition-shadow">
            <div className="flex flex-col gap-1">
              <span className="text-slate-400 font-semibold tracking-wider text-xs uppercase">Visitantes Recentes</span>
              <span className="text-3xl font-bold text-slate-900">{metrics.visitantesCount}</span>
              <span className="text-slate-500 text-xs flex items-center gap-1 mt-1">
                <UserPlus className="h-3.5 w-3.5 text-emerald-500" />
                <span>Aguardando consolidação</span>
              </span>
            </div>
            <div className="bg-emerald-50 p-4 rounded-2xl text-emerald-600">
              <UserPlus className="h-6 w-6" />
            </div>
          </div>

          <div className="bg-white p-6 rounded-2xl border border-slate-200/60 shadow-sm flex items-center justify-between hover:shadow-md transition-shadow">
            <div className="flex flex-col gap-1">
              <span className="text-slate-400 font-semibold tracking-wider text-xs uppercase">Relatórios Semanais</span>
              <span className="text-3xl font-bold text-slate-900">{metrics.relatoriosPercent}%</span>
              <span className="text-slate-500 text-xs flex items-center gap-1 mt-1">
                <Check className="h-3.5 w-3.5 text-blue-500" />
                <span>Meta semanal de 90%</span>
              </span>
            </div>
            <div className="bg-amber-50 p-4 rounded-2xl text-amber-600">
              <FileText className="h-6 w-6" />
            </div>
          </div>

        </section>

        {/* LAYOUT DE DUAS COLUNAS */}
        <section className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          
          {/* COLUNA ESQUERDA: ALERTAS DE IA & LISTA DE AÇÕES (60% / 7 COLS) */}
          <div className="lg:col-span-7 flex flex-col gap-6">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-xl font-bold text-slate-900">Alertas Inteligentes & Ações Recomendadas</h2>
                <p className="text-slate-500 text-sm mt-0.5">Central de assistência gerada pela inteligência artificial PastorAI.</p>
              </div>
            </div>

            {/* LISTA DE ALERTAS */}
            <div className="flex flex-col gap-3">
              {alerts.length === 0 ? (
                <div className="bg-white rounded-2xl p-8 border border-slate-200 text-center flex flex-col items-center gap-2">
                  <Check className="h-8 w-8 text-emerald-500 bg-emerald-50 p-1.5 rounded-full" />
                  <span className="font-semibold text-slate-800">Tudo em dia!</span>
                  <span className="text-slate-500 text-xs">Nenhum alerta de atenção pendente para hoje.</span>
                </div>
              ) : (
                alerts.map((alert) => (
                  <div 
                    key={alert.id}
                    className={`p-5 rounded-2xl bg-white border shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4 transition-all hover:translate-x-1 ${
                      alert.type === 'urgencia' ? 'border-l-4 border-l-red-500 border-slate-200' :
                      alert.type === 'acolhimento' ? 'border-l-4 border-l-emerald-500 border-slate-200' :
                      'border-l-4 border-l-amber-500 border-slate-200'
                    }`}
                  >
                    <div className="flex items-start gap-4">
                      <div className={`p-2.5 rounded-xl shrink-0 ${
                        alert.type === 'urgencia' ? 'bg-red-50 text-red-600' :
                        alert.type === 'acolhimento' ? 'bg-emerald-50 text-emerald-600' :
                        'bg-amber-50 text-amber-600'
                      }`}>
                        <AlertCircle className="h-5 w-5" />
                      </div>
                      <div className="flex flex-col gap-1">
                        <span className="font-bold text-slate-900 text-sm">{alert.title}</span>
                        <p className="text-slate-600 text-xs leading-relaxed">{alert.description}</p>
                      </div>
                    </div>

                    <button
                      onClick={() => handleActionClick(alert.phone, alert.message)}
                      className={`shrink-0 flex items-center justify-center gap-1.5 text-xs font-semibold px-4 py-2 rounded-xl border cursor-pointer transition-all ${
                        alert.type === 'urgencia' ? 'bg-red-50 text-red-700 border-red-100 hover:bg-red-100' :
                        alert.type === 'acolhimento' ? 'bg-emerald-50 text-emerald-700 border-emerald-100 hover:bg-emerald-100' :
                        'bg-amber-50 text-amber-700 border-amber-100 hover:bg-amber-100'
                      }`}
                    >
                      <MessageSquare className="h-3.5 w-3.5" />
                      <span>{alert.actionLabel}</span>
                    </button>
                  </div>
                ))
              )}
            </div>

            {/* TABELA DE VISITANTES PENDENTES */}
            <div className="bg-white rounded-2xl border border-slate-200/60 shadow-sm overflow-hidden mt-2">
              <div className="p-5 border-b border-slate-100 flex items-center justify-between">
                <div>
                  <h3 className="font-bold text-slate-900">Novos Visitantes Cadastrados</h3>
                  <p className="text-xs text-slate-500 mt-0.5">Vindos automaticamente via fluxo conversacional do WhatsApp.</p>
                </div>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm border-collapse">
                  <thead>
                    <tr className="bg-slate-50 border-b border-slate-100 text-slate-400 font-semibold text-xs uppercase tracking-wider">
                      <th className="py-3 px-5">Nome</th>
                      <th className="py-3 px-5">Telefone</th>
                      <th className="py-3 px-5">Bairro</th>
                      <th className="py-3 px-5">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-50 text-slate-700">
                    {visitors.map((visitor) => (
                      <tr key={visitor.id} className="hover:bg-slate-50/50 transition-colors">
                        <td className="py-3.5 px-5 font-semibold text-slate-900">{visitor.nome}</td>
                        <td className="py-3.5 px-5 text-slate-500 text-xs">{visitor.telefone}</td>
                        <td className="py-3.5 px-5 text-xs">{visitor.bairro}</td>
                        <td className="py-3.5 px-5">
                          <span className={`px-2 py-0.5 rounded-full text-2xs font-bold uppercase tracking-wider ${
                            visitor.status === 'pendente' ? 'bg-red-50 text-red-600' : 'bg-blue-50 text-blue-600'
                          }`}>
                            {visitor.status === 'pendente' ? 'Pendente' : 'Em Consolidação'}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

          </div>

          {/* COLUNA DIREITA: RELATÓRIOS RECENTES DE CÉLULAS (40% / 5 COLS) */}
          <div className="lg:col-span-5 flex flex-col gap-6">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-xl font-bold text-slate-900">Relatórios Recentes</h2>
                <p className="text-slate-500 text-sm mt-0.5">Últimas reuniões enviadas por WhatsApp.</p>
              </div>
              <button
                onClick={() => setShowQuickReport(true)}
                className="flex items-center gap-1.5 text-xs font-semibold bg-blue-600 hover:bg-blue-700 text-white px-3.5 py-2 rounded-xl transition-all shadow-sm shadow-blue-200 cursor-pointer"
              >
                <Plus className="h-4 w-4" />
                <span>Simular Relatório</span>
              </button>
            </div>

            {/* LISTA DE RELATÓRIOS RECENTES */}
            <div className="flex flex-col gap-4">
              {reports.map((report) => (
                <div key={report.id} className="bg-white rounded-2xl p-5 border border-slate-200/60 shadow-sm flex flex-col gap-3">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900 text-sm">{report.celula_nome}</span>
                    <span className="text-slate-400 text-2xs font-semibold uppercase tracking-wider">{report.data_reuniao}</span>
                  </div>
                  
                  {/* Métricas do Relatório */}
                  <div className="grid grid-cols-3 gap-2 py-2 border-y border-slate-50 text-center">
                    <div className="flex flex-col">
                      <span className="text-slate-400 text-3xs uppercase tracking-wide font-medium">Membros</span>
                      <span className="font-bold text-slate-800 text-sm">{report.presentes}</span>
                    </div>
                    <div className="flex flex-col border-x border-slate-100">
                      <span className="text-slate-400 text-3xs uppercase tracking-wide font-medium">Visitantes</span>
                      <span className="font-bold text-slate-800 text-sm">{report.visitantes}</span>
                    </div>
                    <div className="flex flex-col">
                      <span className="text-slate-400 text-3xs uppercase tracking-wide font-medium">Decisões</span>
                      <span className="font-bold text-blue-600 text-sm">{report.decisoes_fe}</span>
                    </div>
                  </div>

                  {/* Observações */}
                  {report.observacoes && (
                    <div className="bg-slate-50 p-2.5 rounded-xl border border-slate-100 text-xs text-slate-600 leading-relaxed italic flex gap-1.5">
                      <Heart className="h-4 w-4 text-red-400 shrink-0 mt-0.5" />
                      <span>"{report.observacoes}"</span>
                    </div>
                  )}
                </div>
              ))}
            </div>

          </div>

        </section>

      </main>

      {/* QUICK REPORT DIALOG (SIMULADOR DO FLUXO DO WHATSAPP) */}
      {showQuickReport && (
        <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4 z-50 animate-fade-in">
          <div className="bg-white rounded-2xl w-full max-w-md p-6 border border-slate-100 shadow-xl flex flex-col gap-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <span className="font-bold text-slate-900 text-base">Simulador de Relatório</span>
              <button 
                onClick={() => setShowQuickReport(false)}
                className="text-slate-400 hover:text-slate-600 cursor-pointer text-sm font-semibold"
              >
                Fechar
              </button>
            </div>

            <form onSubmit={handleAddReport} className="flex flex-col gap-4 text-sm">
              <div className="flex flex-col gap-1.5">
                <label className="font-semibold text-slate-700">Selecione a Célula:</label>
                <select 
                  value={selectedCelula} 
                  onChange={(e) => setSelectedCelula(e.target.value)}
                  className="w-full p-2.5 rounded-xl border border-slate-200 bg-slate-50"
                >
                  <option value="Célula Zona Sul">Célula Zona Sul</option>
                  <option value="Célula Zona Norte">Célula Zona Norte</option>
                  <option value="Célula Alphaville">Célula Alphaville</option>
                </select>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div className="flex flex-col gap-1.5">
                  <label className="font-semibold text-slate-700 text-xs">Membros:</label>
                  <input 
                    type="number" 
                    value={numPresentes} 
                    onChange={(e) => setNumPresentes(Number(e.target.value))}
                    min="0"
                    className="p-2 border border-slate-200 rounded-xl text-center"
                  />
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="font-semibold text-slate-700 text-xs">Visitantes:</label>
                  <input 
                    type="number" 
                    value={numVisitantes} 
                    onChange={(e) => setNumVisitantes(Number(e.target.value))}
                    min="0"
                    className="p-2 border border-slate-200 rounded-xl text-center"
                  />
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="font-semibold text-slate-700 text-xs">Decisões:</label>
                  <input 
                    type="number" 
                    value={numDecisoes} 
                    onChange={(e) => setNumDecisoes(Number(e.target.value))}
                    min="0"
                    className="p-2 border border-slate-200 rounded-xl text-center"
                  />
                </div>
              </div>

              <div className="flex flex-col gap-1.5">
                <label className="font-semibold text-slate-700">Observações / Pedido de Oração:</label>
                <textarea 
                  value={obs} 
                  onChange={(e) => setObs(e.target.value)}
                  placeholder="Incrível! Duas vidas se entregaram..."
                  rows={3}
                  className="w-full p-2.5 rounded-xl border border-slate-200 placeholder:text-slate-300"
                />
              </div>

              <button 
                type="submit"
                className="w-full bg-blue-600 hover:bg-blue-700 text-white p-3 rounded-xl font-semibold shadow-md cursor-pointer transition-all"
              >
                Adicionar Relatório
              </button>
            </form>
          </div>
        </div>
      )}

      {/* FOOTER */}
      <footer className="bg-slate-900 text-slate-400 text-xs py-6 text-center border-t border-slate-800 mt-auto">
        <p>© 2026 PastorAI / Church OS. Todos os direitos reservados. Conectando o pastoreio à tecnologia.</p>
      </footer>

    </div>
  );
}
