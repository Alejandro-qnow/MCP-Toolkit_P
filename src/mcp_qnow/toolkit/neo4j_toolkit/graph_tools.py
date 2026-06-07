import json
from typing import Any

from mcp_qnow.toolkit.neo4j_toolkit.cypher_tools import neo4j_driver
from mcp_qnow.toolkit.utility_toolkit.json_response import err, ok
from mcp_qnow.toolkit.utility_toolkit.settings import get_settings


def general_query(query: str, parameters: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    settings = get_settings()
    with neo4j_driver() as driver:
        with driver.session(database=settings.neo4j_database) as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]


def search_by_cedula(cedula: str) -> str:
    try:
        query = """
        MATCH (c:Cedula)<-[:ASOCIADO_A]-(p:Persona)
        WHERE c.cedula CONTAINS $cedula
        RETURN c.cedula AS cedula, p.nombre AS nombre
        LIMIT 10
        """
        records = general_query(query, {"cedula": cedula})
        if not records:
            return err("No se encontró persona con esa cédula")
        first = records[0]
        return ok({"cedula": first["cedula"], "nombre": first["nombre"], "matches": records})
    except Exception as exc:
        return err(f"Error en la consulta: {exc}")


def search_by_transaccion(transaccion: str) -> str:
    try:
        query = """
        MATCH (t:Transaccion {transaccion: $transaccion})
        OPTIONAL MATCH (p:Persona)-[:REALIZA|REALIZADA_POR]->(t)
        RETURN t AS transaccion, collect(DISTINCT p) AS personas
        """
        records = general_query(query, {"transaccion": transaccion})
        if not records:
            return err("No se encontró transacción")
        record = records[0]
        tx = record.get("transaccion")
        tx_data = dict(tx) if tx else {}
        personas = [dict(p) for p in record.get("personas", []) if p]
        return ok({"transaccion": tx_data, "personas": personas})
    except Exception as exc:
        return err(f"Error en la consulta: {exc}")


def search_by_nombre(nombre: str) -> str:
    try:
        query = """
        MATCH (p:Persona)
        WHERE toLower(p.nombre) CONTAINS toLower($nombre)
        RETURN p AS persona
        LIMIT 20
        """
        records = general_query(query, {"nombre": nombre})
        if not records:
            return err("No se encontraron personas")
        personas = [dict(record["persona"]) for record in records]
        return ok({"personas": personas, "total": len(personas)})
    except Exception as exc:
        return err(f"Error en la consulta: {exc}")


def search_by_cuenta(cuenta: str) -> str:
    try:
        query = """
        MATCH (c:Cliente)
        WHERE c.cuenta CONTAINS $cuenta OR c.numero_cuenta CONTAINS $cuenta
        OPTIONAL MATCH (p:Persona)-[:TIENE]->(c)
        RETURN c AS cliente, collect(DISTINCT p) AS personas
        LIMIT 10
        """
        records = general_query(query, {"cuenta": cuenta})
        if not records:
            return err("No se encontró cuenta")
        record = records[0]
        return ok(
            {
                "cliente": dict(record["cliente"]),
                "personas": [dict(p) for p in record.get("personas", []) if p],
            }
        )
    except Exception as exc:
        return err(f"Error en la consulta: {exc}")


def search_by_pattern(pattern: str) -> str:
    try:
        query = """
        MATCH (pat:Pattern)
        WHERE toLower(pat.name) CONTAINS toLower($pattern)
           OR toLower(coalesce(pat.pattern_type, '')) CONTAINS toLower($pattern)
        RETURN pat AS pattern
        LIMIT 20
        """
        records = general_query(query, {"pattern": pattern})
        if not records:
            return err("No se encontraron patrones")
        patterns = [dict(record["pattern"]) for record in records]
        return ok({"patterns": patterns, "total": len(patterns)})
    except Exception as exc:
        return err(f"Error en la consulta: {exc}")


def get_high_degree_nodes(label: str, limit: int = 10) -> str:
    try:
        query = f"""
        MATCH (n:{label})
        OPTIONAL MATCH (n)-[r]-()
        WITH n, count(r) AS degree
        RETURN n AS node, degree
        ORDER BY degree DESC
        LIMIT $limit
        """
        records = general_query(query, {"limit": limit})
        nodes = [{"node": dict(record["node"]), "degree": record["degree"]} for record in records]
        return ok({"nodes": nodes})
    except Exception as exc:
        return err(f"Error en la consulta: {exc}")


def analyze_network_structure() -> str:
    try:
        node_query = """
        MATCH (n)
        RETURN labels(n) AS node_labels, count(*) AS count
        ORDER BY count DESC
        """
        rel_query = "MATCH ()-[r]->() RETURN count(r) AS total_relationships"
        node_dist = general_query(node_query)
        rel_total = general_query(rel_query)[0]["total_relationships"]
        total_nodes = sum(row["count"] for row in node_dist)
        return ok(
            {
                "total_nodes": total_nodes,
                "total_relationships": rel_total,
                "node_distribution": node_dist,
            }
        )
    except Exception as exc:
        return err(f"Error en la consulta: {exc}")


def get_degree_centrality(label: str = "Persona", limit: int = 10) -> str:
    return get_high_degree_nodes(label, limit)


def get_network_metrics() -> str:
    return analyze_network_structure()


def search_by_degree_centrality(degree: int) -> str:
    try:
        query = """
        MATCH (p:Persona)
        OPTIONAL MATCH (p)-[r]-()
        WITH p, count(r) AS degree_centrality
        WHERE degree_centrality = $degree
        RETURN p.nombre AS nombre, degree_centrality
        ORDER BY nombre
        """
        records = general_query(query, {"degree": degree})
        if not records:
            return err(f"No se encontraron personas con centralidad de grado {degree}")
        return ok(
            {
                "personas": records,
                "total": len(records),
                "target_degree": degree,
            }
        )
    except Exception as exc:
        return err(f"Error en la consulta: {exc}")
