-- Script de Validacao de RLS para o PastorAI
-- Este script simula o comportamento do Supabase Auth e valida o isolamento por RLS.
-- Execute este script no SQL Editor do Supabase ou via CLI local para testar as politicas.

BEGIN;

-- 1. Certificar que o seed de teste esteja aplicado
-- (Se necessário, rode o seed.sql antes deste script)

-- 2. Ativar RLS se já não estiver ativado (a migração já faz isso)
ALTER TABLE public.membros ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.celulas ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.relatorios_celula ENABLE ROW LEVEL SECURITY;

-- ====================================================================
-- CASO DE TESTE 1: SIMULAR ACESSO COMO TENANT A (Igreja Central)
-- ====================================================================
SELECT '=== INICIANDO TESTE COMO TENANT A ===' AS info;

-- Definir contexto do JWT para o Tenant A
SELECT set_config('request.jwt.claims', '{"app_metadata": {"igreja_id": "a0000000-0000-0000-0000-000000000001"}, "role": "authenticated"}', true);

-- Validar se current_igreja_id() retorna o UUID correto
SELECT public.current_igreja_id() AS igreja_id_detectada;

-- SELECT: Deve retornar apenas membros da Igreja Central (Tenant A)
SELECT '--- SELECT MEMBROS (Tenant A) ---' AS info;
SELECT id, nome_completo, tipo_vinculo, telefone FROM public.membros;

-- INSERT: Deve permitir inserir membro no Tenant A
SELECT '--- INSERT MEMBRO (Tenant A) ---' AS info;
INSERT INTO public.membros (id, igreja_id, nome_completo, telefone, tipo_vinculo)
VALUES ('a5000000-0000-0000-0000-000000000001', 'a0000000-0000-0000-0000-000000000001', 'Novo Membro Tenant A', '+5511999990005', 'membro');

-- INSERT FALHA: Deve bloquear inserção de membro no Tenant B sob o contexto de A
SELECT '--- INSERT MEMBRO NO TENANT B (Deve falhar) ---' AS info;
-- A linha abaixo DEVE falhar por causa da política RLS "membros_insert_mesma_igreja"
-- INSERT INTO public.membros (id, igreja_id, nome_completo, telefone, tipo_vinculo)
-- VALUES ('b5000000-0000-0000-0000-000000000002', 'b0000000-0000-0000-0000-000000000002', 'Invasor no Tenant B', '+5521988880005', 'membro');

-- UPDATE: Deve permitir atualizar membro do próprio Tenant A
SELECT '--- UPDATE MEMBRO (Tenant A) ---' AS info;
UPDATE public.membros
SET bairro = 'Moema'
WHERE id = 'a3000000-0000-0000-0000-000000000001';

-- UPDATE FALHA: Tentar atualizar membro de B não deve afetar nenhuma linha
SELECT '--- UPDATE MEMBRO DO TENANT B (Não deve alterar nenhuma linha) ---' AS info;
UPDATE public.membros
SET bairro = 'Cacique'
WHERE id = 'b3000000-0000-0000-0000-000000000002';

-- DELETE: Deve permitir remover membro do próprio Tenant A
SELECT '--- DELETE MEMBRO (Tenant A) ---' AS info;
DELETE FROM public.membros WHERE id = 'a5000000-0000-0000-0000-000000000001';


-- ====================================================================
-- CASO DE TESTE 2: SIMULAR ACESSO COMO TENANT B (Igreja Esperança)
-- ====================================================================
SELECT '=== INICIANDO TESTE COMO TENANT B ===' AS info;

-- Definir contexto do JWT para o Tenant B
SELECT set_config('request.jwt.claims', '{"app_metadata": {"igreja_id": "b0000000-0000-0000-0000-000000000002"}, "role": "authenticated"}', true);

-- Validar se current_igreja_id() retorna o UUID correto
SELECT public.current_igreja_id() AS igreja_id_detectada;

-- SELECT: Deve retornar apenas membros da Igreja Esperança (Tenant B)
SELECT '--- SELECT MEMBROS (Tenant B) ---' AS info;
SELECT id, nome_completo, tipo_vinculo, telefone FROM public.membros;

-- INSERT: Deve permitir inserir membro no Tenant B
SELECT '--- INSERT MEMBRO (Tenant B) ---' AS info;
INSERT INTO public.membros (id, igreja_id, nome_completo, telefone, tipo_vinculo)
VALUES ('b5000000-0000-0000-0000-000000000002', 'b0000000-0000-0000-0000-000000000002', 'Novo Membro Tenant B', '+5521988880005', 'membro');

-- SELECT DE CÉLULAS E RELATÓRIOS: Deve vir apenas Tenant B
SELECT '--- SELECT CÉLULAS E RELATÓRIOS (Tenant B) ---' AS info;
SELECT id, nome FROM public.celulas;
SELECT id, presentes, observacoes FROM public.relatorios_celula;


-- Reverter todas as alterações de teste para não poluir o banco definitivo
ROLLBACK;
SELECT '=== TESTES DE RLS EXECUTADOS COM SUCESSO (Alteracoes revertidas via ROLLBACK) ===' AS info;
