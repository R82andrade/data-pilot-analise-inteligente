"""Descrições das ferramentas para o function calling do OpenRouter.

O modelo só escolhe qual função chamar; quem calcula é o Python
(src/metricas.py). Nenhum número nasce no modelo.
"""
from src import metricas

FUNCOES = {
    "receita_total": metricas.receita_total,
    "total_pedidos": metricas.total_pedidos,
    "ticket_medio": metricas.ticket_medio,
    "clientes_unicos": metricas.clientes_unicos,
    "taxa_cancelamento": metricas.taxa_cancelamento,
    "receita_por_mes": metricas.receita_por_mes,
    "receita_por_categoria": metricas.receita_por_categoria,
    "top_cidades": metricas.top_cidades,
    "receita_media_por_cliente": metricas.receita_media_por_cliente,
    "receita_por_periodo": metricas.receita_por_periodo,
}

DESCRICOES = {
    "receita_total": "Receita total dos pedidos concluídos, em reais.",
    "total_pedidos": "Quantidade de pedidos concluídos.",
    "ticket_medio": "Valor médio por pedido concluído, em reais.",
    "clientes_unicos": "Quantidade de clientes únicos com pedido concluído.",
    "taxa_cancelamento": "Percentual de pedidos cancelados (0 a 100).",
    "receita_por_mes": "Receita por mês (AAAA-MM) dos pedidos concluídos.",
    "receita_por_categoria": "Receita por categoria de produto.",
    "top_cidades": "Cidades com maior receita (top 5 por padrão).",
    "receita_media_por_cliente": "Receita média por cliente, em reais.",
    "receita_por_periodo": "Receita e pedidos entre data_inicio e data_fim "
                           "(formato AAAA-MM-DD).",
}


def esquemas() -> list[dict]:
    """Monta os schemas de ferramentas no formato OpenAI/OpenRouter."""
    lista = []
    for nome, descricao in DESCRICOES.items():
        parametros = {"type": "object", "properties": {}}
        if nome == "receita_por_periodo":
            parametros = {
                "type": "object",
                "properties": {
                    "data_inicio": {"type": "string",
                                    "description": "Data inicial AAAA-MM-DD"},
                    "data_fim": {"type": "string",
                                 "description": "Data final AAAA-MM-DD"},
                },
                "required": ["data_inicio", "data_fim"],
            }
        elif nome == "top_cidades":
            parametros = {
                "type": "object",
                "properties": {
                    "n": {"type": "integer",
                          "description": "Quantidade de cidades"},
                },
            }
        lista.append({
            "type": "function",
            "function": {
                "name": nome,
                "description": descricao,
                "parameters": parametros,
            },
        })
    return lista
