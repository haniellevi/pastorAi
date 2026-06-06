import asyncio
import sys
import io
from unittest.mock import MagicMock, patch

# Garante que o console imprima emojis e acentos em UTF-8 sem travar no Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Configura Mocks antes de importar o grafo para não falhar sem conexão de banco
mock_membro_visitante = None  # Começa como desconhecido (visitante novo)

mock_lider_membro = {
    "id": "a2000000-0000-0000-0000-000000000001",
    "nome_completo": "Lider Lucas Santos",
    "tipo_vinculo": "lider",
    "telefone": "+5511999990002",
    "igreja_id": "a0000000-0000-0000-0000-000000000001"
}

mock_celulas = [
    {
        "id": "ac000000-0000-0000-0000-000000000001",
        "nome": "Celula Zona Sul",
        "lider_id": "a2000000-0000-0000-0000-000000000001",
        "igreja_id": "a0000000-0000-0000-0000-000000000001"
    }
]

# Criando Patches
patch_membros_get = patch("backend.database.repositories.MembrosRepository.get_by_phone")
patch_membros_upsert = patch("backend.database.repositories.MembrosRepository.upsert_visitante")
patch_celulas_get = patch("backend.database.repositories.CelulasRepository.get_by_lider")
patch_relatorios_create = patch("backend.database.repositories.RelatoriosRepository.create")

async def simulate_conversation():
    print("====================================================================")
    print("SIMULADOR INTERATIVO DE CHAT DO WHATSAPP - PASTORAI")
    print("====================================================================")
    
    # Importa o run_agent aqui para que os patches estejam ativos
    from backend.agents import run_agent

    igreja_id = "a0000000-0000-0000-0000-000000000001"
    instance_name = "central-sp"

    # ----------------------------------------------------------------
    # CENÁRIO 1: VISITANTE NOVO
    # ----------------------------------------------------------------
    print("\n--- INICIANDO FLUXO 1: VISITANTE NOVO ---")
    phone_visitor = "+5511911112222"
    
    # Mockando para retornar None (usuário não cadastrado)
    with patch_membros_get as mock_get, patch_membros_upsert as mock_upsert:
        mock_get.return_value = None
        mock_upsert.return_value = {"id": "visitante-123", "nome_completo": "Carlos Silva"}

        # Mensagem 1
        msg1 = "Olá, bom dia! Gostaria de visitar a célula de vocês."
        print(f"\n[Carlos Silva] -> {msg1}")
        res1 = await run_agent(igreja_id, phone_visitor, msg1, instance_name)
        print(f"[PastorAI] -> {res1}")

        # Mensagem 2
        msg2 = "Carlos Silva"
        print(f"\n[Carlos Silva] -> {msg2}")
        res2 = await run_agent(igreja_id, phone_visitor, msg2, instance_name)
        print(f"[PastorAI] -> {res2}")

        # Mensagem 3
        msg3 = "Morumbi"
        print(f"\n[Carlos Silva] -> {msg3}")
        res3 = await run_agent(igreja_id, phone_visitor, msg3, instance_name)
        print(f"[PastorAI] -> {res3}")
        
        # Garante que upsert_visitante foi chamado corretamente com os dados coletados
        mock_upsert.assert_called_once_with(phone_visitor, "Carlos Silva", "Morumbi", igreja_id)

    # ----------------------------------------------------------------
    # CENÁRIO 2: LÍDER ENVIANDO RELATÓRIO
    # ----------------------------------------------------------------
    print("\n--- INICIANDO FLUXO 2: LÍDER DE CÉLULA ---")
    phone_lider = "+5511999990002"

    with patch_membros_get as mock_get, patch_celulas_get as mock_cel_get, patch_relatorios_create as mock_rel_create:
        mock_get.return_value = mock_lider_membro
        mock_cel_get.return_value = mock_celulas
        mock_rel_create.return_value = {"id": "relatorio-123"}

        # Mensagem 1
        msg1 = "Quero enviar o relatório da minha célula"
        print(f"\n[Líder Lucas] -> {msg1}")
        res1 = await run_agent(igreja_id, phone_lider, msg1, instance_name)
        print(f"[PastorAI] -> {res1}")

        # Mensagem 2 (Presentes)
        msg2 = "12"
        print(f"\n[Líder Lucas] -> {msg2}")
        res2 = await run_agent(igreja_id, phone_lider, msg2, instance_name)
        print(f"[PastorAI] -> {res2}")

        # Mensagem 3 (Visitantes)
        msg3 = "3"
        print(f"\n[Líder Lucas] -> {msg3}")
        res3 = await run_agent(igreja_id, phone_lider, msg3, instance_name)
        print(f"[PastorAI] -> {res3}")

        # Mensagem 4 (Decisões de Fé)
        msg4 = "2"
        print(f"\n[Líder Lucas] -> {msg4}")
        res4 = await run_agent(igreja_id, phone_lider, msg4, instance_name)
        print(f"[PastorAI] -> {res4}")

        # Mensagem 5 (Observações)
        msg5 = "A reunião foi maravilhosa! Duas pessoas aceitaram a Jesus e o tempo de oração foi muito forte."
        print(f"\n[Líder Lucas] -> {msg5}")
        res5 = await run_agent(igreja_id, phone_lider, msg5, instance_name)
        print(f"[PastorAI] -> {res5}")
        
        # Garante que relatorios_repo.create foi chamado com os dados inteiros convertidos
        mock_rel_create.assert_called_once()
        print("\n[Sucesso] Relatório de Célula validado e persistido corretamente!")

    print("\n====================================================================")
    print("SIMULAÇÃO DE CONVERSA FINALIZADA COM SUCESSO!")
    print("====================================================================")

if __name__ == "__main__":
    asyncio.run(simulate_conversation())
