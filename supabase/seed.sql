-- Seed de desenvolvimento do PastorAI
-- Dois Tenants (Igrejas) para testar o isolamento por RLS de forma robusta

-- 1. Igrejas
INSERT INTO public.igrejas (id, nome_fantasia, cnpj, ativo, evolution_instance) VALUES
('a0000000-0000-0000-0000-000000000001', 'Igreja Central de Teste', '12.345.678/0001-90', true, 'central-sp'),
('b0000000-0000-0000-0000-000000000002', 'Igreja da Esperanca (Tenant B)', '98.765.432/0001-21', true, 'esperanca-rj')
ON CONFLICT (id) DO NOTHING;

-- 2. Membros da Igreja Central (Tenant A)
INSERT INTO public.membros (id, igreja_id, nome_completo, telefone, tipo_vinculo, status_consolidacao, bairro) VALUES
('a1000000-0000-0000-0000-000000000001', 'a0000000-0000-0000-0000-000000000001', 'Pastor Andre Oliveira', '+5511999990001', 'pastor', 'n/a', 'Centro'),
('a2000000-0000-0000-0000-000000000001', 'a0000000-0000-0000-0000-000000000001', 'Lider Lucas Santos', '+5511999990002', 'lider', 'n/a', 'Vila Mariana'),
('a3000000-0000-0000-0000-000000000001', 'a0000000-0000-0000-0000-000000000001', 'Membro Marcos Lima', '+5511999990003', 'membro', 'n/a', 'Pinheiros'),
('a4000000-0000-0000-0000-000000000001', 'a0000000-0000-0000-0000-000000000001', 'Visitante Vinicius Rosa', '+5511999990004', 'visitante', 'pendente', 'Butanta')
ON CONFLICT (id) DO NOTHING;

-- 3. Membros da Igreja Esperanca (Tenant B)
INSERT INTO public.membros (id, igreja_id, nome_completo, telefone, tipo_vinculo, status_consolidacao, bairro) VALUES
('b1000000-0000-0000-0000-000000000002', 'b0000000-0000-0000-0000-000000000002', 'Pastora Beatriz Santos', '+5521988880001', 'pastor', 'n/a', 'Copacabana'),
('b2000000-0000-0000-0000-000000000002', 'b0000000-0000-0000-0000-000000000002', 'Lider Bruno Costa', '+5521988880002', 'lider', 'n/a', 'Ipanema'),
('b3000000-0000-0000-0000-000000000002', 'b0000000-0000-0000-0000-000000000002', 'Membro Bianca Melo', '+5521988880003', 'membro', 'n/a', 'Leblon'),
('b4000000-0000-0000-0000-000000000002', 'b0000000-0000-0000-0000-000000000002', 'Visitante Barbara Silva', '+5521988880004', 'visitante', 'pendente', 'Botafogo')
ON CONFLICT (id) DO NOTHING;

-- 4. Celulas (Tenant A)
INSERT INTO public.celulas (id, igreja_id, nome, lider_id, dia_reuniao) VALUES
('ac000000-0000-0000-0000-000000000001', 'a0000000-0000-0000-0000-000000000001', 'Celula Zona Sul', 'a2000000-0000-0000-0000-000000000001', 'Quarta-feira 20h')
ON CONFLICT (id) DO NOTHING;

-- 5. Celulas (Tenant B)
INSERT INTO public.celulas (id, igreja_id, nome, lider_id, dia_reuniao) VALUES
('bc000000-0000-0000-0000-000000000002', 'b0000000-0000-0000-0000-000000000002', 'Celula Ipanema Beach', 'b2000000-0000-0000-0000-000000000002', 'Quinta-feira 19:30h')
ON CONFLICT (id) DO NOTHING;

-- 6. Relatorios de Celula (Tenant A)
INSERT INTO public.relatorios_celula (id, igreja_id, celula_id, data_reuniao, presentes, visitantes, decisoes_fe, observacoes) VALUES
('ae000000-0000-0000-0000-000000000001', 'a0000000-0000-0000-0000-000000000001', 'ac000000-0000-0000-0000-000000000001', CURRENT_DATE - INTERVAL '3 days', 8, 2, 1, 'Reuniao maravilhosa, vidas impactadas!')
ON CONFLICT (id) DO NOTHING;

-- 7. Relatorios de Celula (Tenant B)
INSERT INTO public.relatorios_celula (id, igreja_id, celula_id, data_reuniao, presentes, visitantes, decisoes_fe, observacoes) VALUES
('be000000-0000-0000-0000-000000000002', 'b0000000-0000-0000-0000-000000000002', 'bc000000-0000-0000-0000-000000000002', CURRENT_DATE - INTERVAL '2 days', 5, 1, 0, 'Tempo otimo de comunhao e oracao.')
ON CONFLICT (id) DO NOTHING;
