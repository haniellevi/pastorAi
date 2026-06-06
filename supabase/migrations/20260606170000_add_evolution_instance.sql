-- Adiciona coluna para mapear instância da Evolution API ao Tenant (Igreja)
ALTER TABLE public.igrejas ADD COLUMN IF NOT EXISTS evolution_instance text UNIQUE;

-- Atualiza dados de seed existentes com nomes de instância de exemplo
UPDATE public.igrejas 
SET evolution_instance = 'central-sp' 
WHERE id = 'a0000000-0000-0000-0000-000000000001';

UPDATE public.igrejas 
SET evolution_instance = 'esperanca-rj' 
WHERE id = 'b0000000-0000-0000-0000-000000000002';
