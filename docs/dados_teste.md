# Dados de Teste / Seed de Desenvolvimento - PastorAI

Para fins de desenvolvimento e testes do MVP, criamos um arquivo `supabase/seed.sql` com dois tenants distintos. Isso permite validar tanto o funcionamento básico quanto o isolamento multitenant (RLS).

## Tenants Cadastrados

### 1. Igreja Central de Teste (Tenant A)
- **ID da Igreja:** `a0000000-0000-0000-0000-000000000001`
- **Membros:**
  - **Pastor:** Andre Oliveira (`a1000000-0000-0000-0000-000000000001`) — `+5511999990001`
  - **Líder:** Lucas Santos (`a2000000-0000-0000-0000-000000000001`) — `+5511999990002`
  - **Membro:** Marcos Lima (`a3000000-0000-0000-0000-000000000001`) — `+5511999990003`
  - **Visitante:** Vinicius Rosa (`a4000000-0000-0000-0000-000000000001`) — `+5511999990004` (Status: `pendente`)
- **Célula:**
  - `Celula Zona Sul` (`ac000000-0000-0000-0000-000000000001`), liderada por Lucas Santos. Encontro: Quarta-feira 20h.
- **Relatório de Célula:**
  - Enviado há 3 dias (`ae000000-0000-0000-0000-000000000001`). Presentes: 8, Visitantes: 2, Decisões: 1.

---

### 2. Igreja da Esperança (Tenant B)
- **ID da Igreja:** `b0000000-0000-0000-0000-000000000002`
- **Membros:**
  - **Pastora:** Beatriz Santos (`b1000000-0000-0000-0000-000000000002`) — `+5521988880001`
  - **Líder:** Bruno Costa (`b2000000-0000-0000-0000-000000000002`) — `+5521988880002`
  - **Membro:** Bianca Melo (`b3000000-0000-0000-0000-000000000002`) — `+5521988880003`
  - **Visitante:** Barbara Silva (`b4000000-0000-0000-0000-000000000002`) — `+5521988880004` (Status: `pendente`)
- **Célula:**
  - `Celula Ipanema Beach` (`bc000000-0000-0000-0000-000000000002`), liderada por Bruno Costa. Encontro: Quinta-feira 19:30h.
- **Relatório de Célula:**
  - Enviado há 2 days (`be000000-0000-0000-0000-000000000002`). Presentes: 5, Visitantes: 1, Decisões: 0.

---

## Como Aplicar o Seed localmente

Se estiver rodando o Supabase CLI localmente:
```bash
npx supabase db reset
```
ou
```bash
npx supabase db seed
```
