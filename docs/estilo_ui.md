# Guia de Estilo de UI e Experiência do Usuário (UX) - PastorAI

Este documento define as diretrizes de design, paleta de cores, tipografia, componentes e padrões visuais do **Dashboard Pastoral** do PastorAI. Ele garante consistência, acessibilidade e profissionalismo no desenvolvimento do frontend Next.js.

---

## 1. Princípios de Design (A Visão Pastoral)

O Pastor/Líder de igreja tem uma rotina dinâmica e, muitas vezes, lida com múltiplos problemas ao mesmo tempo. O dashboard deve ser:
*   **Focado em Ação:** Menos gráficos de vaidade, mais listas de ação direcionadas (ex: "X pessoas precisam de contato hoje").
*   **Acolhedor e Confiável:** Cores calmas e profissionais, transmitindo seriedade, cuidado e organização.
*   **Acessível:** Alto contraste de leitura, fontes legíveis e design responsivo (pastores costumam acessar o dashboard pelo celular enquanto estão na rua realizando visitas).

---

## 2. Paleta de Cores (SaaS Moderno & Sofisticado)

Adotaremos um esquema de cores limpo baseado em tons profundos de azul-marinho (confiança e estabilidade) combinados com detalhes em verde-esmeralda (crescimento e vida) e tons neutros sofisticados.

| Canal de Cor | Cor Hexadecimal | Nome / Uso sugerido |
| :--- | :--- | :--- |
| **Primária (Brand)** | `#0F172A` (Slate 900) | Azul-escuro profundo. Usado em cabeçalhos, textos principais e barra lateral. |
| **Secundária** | `#2563EB` (Blue 600) | Azul Royal. Usado para botões principais, links ativos e destaques. |
| **Acento (Crescimento)** | `#10B981` (Emerald 500) | Verde Esmeralda. Representa saúde espiritual, novos visitantes e confirmações de relatórios. |
| **Alerta / Urgência** | `#EF4444` (Red 500) | Vermelho Coral. Usado para células sem relatórios ou alertas urgentes de atenção. |
| **Fundo Principal** | `#F8FAFC` (Slate 50) | Cinza Claro Neutro. Fundo limpo e livre de poluição visual. |
| **Fundo de Cards** | `#FFFFFF` | Branco Puro. Para dar contraste aos elementos de dados. |

---

## 3. Tipografia

Usaremos a tipografia nativa e moderna suportada nativamente pelo Next.js (`Geist` ou `Inter`):

*   **Títulos Principais (H1):** `font-sans font-bold tracking-tight text-slate-900`
*   **Subtítulos (H2/H3):** `font-sans font-semibold text-slate-800`
*   **Texto de Leitura (Body):** `font-sans text-slate-600 leading-relaxed text-sm`
*   **Rótulos e Metadados:** `font-sans font-medium text-slate-400 text-xs uppercase tracking-wider`

---

## 4. Estrutura Modular da Interface (Dashboard Pastoral)

A tela principal será dividida em três seções lógicas de fácil visualização:

```text
┌────────────────────────────────────────────────────────┐
│  Top Bar: Logo PastorAI | Igreja Central   [Perfil]    │
├────────────────────────────────────────────────────────┤
│  Métricas Principais (Top Bar de KPI)                  │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐    │
│  │ Membros: 142 │ │ Relatórios: 8│ │ Visitantes: 3│    │
│  └──────────────┘ └──────────────┘ └──────────────┘    │
├────────────────────────────────────────────────────────┤
│  Seção Esquerda (60%):          │ Seção Direita (40%): │
│  Alertas de IA & Lista de Ações │ Tabela de Relatórios │
│  - "Célula Zona Sul não enviou" │ Recentes da Semana   │
│  - "Visitante Vinicius aguarda" │                      │
└────────────────────────────────────────────────────────┘
```

### Componentes Chave do MVP:

#### A. Card de Métrica (KPI Card)
*   Visual clean com um ícone sutil, valor em destaque (texto grande) e uma tendência de variação.
*   *Tailwind:* `bg-white p-6 rounded-2xl border border-slate-100 shadow-sm flex items-center justify-between`

#### B. Painel de Alertas de IA (Action List)
*   A "alma" operacional do dashboard. Cada alerta deve ser um card interativo com uma ação imediata.
*   Exemplos de Alertas:
    *   **Alerta de Célula Pendente (Urgência):** "Célula Zona Sul não enviou o relatório de quarta-feira." ➔ Ação: Botão para cobrar líder no WhatsApp.
    *   **Alerta de Visitante (Acolhimento):** "Novo visitante Vinicius Rosa aguarda contato de follow-up." ➔ Ação: Botão que abre o link direto para iniciar chat no WhatsApp com o visitante.

#### C. Tabela de Células / Relatórios Recentes
*   Linhas limpas, com badges coloridas indicando o estado de vínculo do membro ou o resultado da célula.
*   *Tailwind:* `bg-white rounded-2xl border border-slate-100 shadow-sm overflow-hidden`

---

## 5. Estados de Carregamento (Loading) e Vazios (Empty States)

*   **Loading:** Utilizar esqueletos pulsantes (`animate-pulse bg-slate-200`) mantendo o esqueleto do layout original, em vez de spinners genéricos no meio da tela.
*   **Empty States:** Ilustrações leves de linha com texto explicativo acolhedor (ex: "Tudo em dia! Nenhuma célula sem relatório na semana.").
