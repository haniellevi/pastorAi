from typing import Optional, List, Dict, Any
from uuid import UUID
from supabase import Client
from backend.database.client import get_supabase_client

class IgrejasRepository:
    def __init__(self, client: Optional[Client] = None):
        self.client = client or get_supabase_client()

    def get_by_instance(self, instance_name: str) -> Optional[Dict[str, Any]]:
        """Busca uma igreja pelo nome da instância cadastrada na Evolution API."""
        response = (
            self.client.table("igrejas")
            .select("*")
            .eq("evolution_instance", instance_name)
            .eq("ativo", True)
            .execute()
        )
        if response.data and len(response.data) > 0:
            return response.data[0]
        return None


class MembrosRepository:
    def __init__(self, client: Optional[Client] = None):
        self.client = client or get_supabase_client()

    def get_by_phone(self, phone: str, igreja_id: str) -> Optional[Dict[str, Any]]:
        """Busca um membro/visitante/líder/pastor pelo telefone dentro de uma igreja específica (tenant)."""
        response = (
            self.client.table("membros")
            .select("*")
            .eq("igreja_id", igreja_id)
            .eq("telefone", phone)
            .execute()
        )
        if response.data and len(response.data) > 0:
            return response.data[0]
        return None

    def upsert_visitante(self, phone: str, nome: str, bairro: Optional[str], igreja_id: str) -> Dict[str, Any]:
        """Cria ou atualiza um cadastro de visitante."""
        # Tenta buscar se já existe
        membro = self.get_by_phone(phone, igreja_id)
        
        payload = {
            "igreja_id": igreja_id,
            "nome_completo": nome,
            "telefone": phone,
            "tipo_vinculo": "visitante",
            "status_consolidacao": "pendente"
        }
        if bairro:
            payload["bairro"] = bairro

        if membro:
            # Se já existe e é visitante, apenas atualiza
            if membro["tipo_vinculo"] == "visitante":
                response = (
                    self.client.table("membros")
                    .update(payload)
                    .eq("id", membro["id"])
                    .eq("igreja_id", igreja_id)
                    .execute()
                )
                return response.data[0]
            else:
                # Se já é membro/líder/pastor, não rebaixa para visitante, apenas retorna
                return membro
        else:
            # Se não existe, insere
            response = (
                self.client.table("membros")
                .insert(payload)
                .execute()
            )
            return response.data[0]


class CelulasRepository:
    def __init__(self, client: Optional[Client] = None):
        self.client = client or get_supabase_client()

    def get_by_lider(self, lider_id: str, igreja_id: str) -> List[Dict[str, Any]]:
        """Busca todas as células lideradas por um membro específico dentro de uma igreja."""
        response = (
            self.client.table("celulas")
            .select("*")
            .eq("igreja_id", igreja_id)
            .eq("lider_id", lider_id)
            .execute()
        )
        return response.data or []


class RelatoriosRepository:
    def __init__(self, client: Optional[Client] = None):
        self.client = client or get_supabase_client()

    def create(
        self,
        celula_id: str,
        data_reuniao: str,
        presentes: int,
        visitantes: int,
        decisoes_fe: int,
        observacoes: Optional[str],
        igreja_id: str
    ) -> Dict[str, Any]:
        """Registra um novo relatório de célula no banco de dados."""
        payload = {
            "igreja_id": igreja_id,
            "celula_id": celula_id,
            "data_reuniao": data_reuniao,
            "presentes": max(0, presentes),
            "visitantes": max(0, visitantes),
            "decisoes_fe": max(0, decisoes_fe),
            "observacoes": observacoes
        }
        response = (
            self.client.table("relatorios_celula")
            .insert(payload)
            .execute()
        )
        return response.data[0]


class IdempotencyRepository:
    def __init__(self, client: Optional[Client] = None):
        self.client = client or get_supabase_client()

    def is_already_processed(self, message_id: str, igreja_id: str) -> bool:
        """Verifica se uma mensagem já foi processada anteriormente para evitar duplicados."""
        response = (
            self.client.table("processed_messages")
            .select("message_id")
            .eq("message_id", message_id)
            .eq("igreja_id", igreja_id)
            .execute()
        )
        return bool(response.data and len(response.data) > 0)

    def register_processed(self, message_id: str, igreja_id: str) -> Dict[str, Any]:
        """Registra uma mensagem como processada para garantir a idempotência."""
        payload = {
            "message_id": message_id,
            "igreja_id": igreja_id
        }
        response = (
            self.client.table("processed_messages")
            .insert(payload)
            .execute()
        )
        return response.data[0]
