from contextlib import contextmanager
from typing import Any, Iterator

from neo4j import Driver, GraphDatabase

from mcp_qnow.toolkit.utility_toolkit.json_response import err, ok
from mcp_qnow.toolkit.utility_toolkit.settings import get_settings


@contextmanager
def neo4j_driver() -> Iterator[Driver]:
    settings = get_settings()
    driver = GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_user, settings.neo4j_password),
    )
    try:
        yield driver
    finally:
        driver.close()


def run_cypher(query: str, parameters_json: str = "{}") -> str:
    import json

    try:
        parameters: dict[str, Any] = json.loads(parameters_json)
        settings = get_settings()
        with neo4j_driver() as driver:
            with driver.session(database=settings.neo4j_database) as session:
                result = session.run(query, parameters)
                records = [record.data() for record in result]
        return ok({"records": records, "count": len(records)})
    except Exception as exc:
        return err(str(exc))


def list_schema() -> str:
    query = """
    CALL db.labels() YIELD label
    WITH collect(label) AS labels
    CALL db.relationshipTypes() YIELD relationshipType
    RETURN labels, collect(relationshipType) AS relationship_types
    """
    try:
        settings = get_settings()
        with neo4j_driver() as driver:
            with driver.session(database=settings.neo4j_database) as session:
                record = session.run(query).single()
        if not record:
            return ok({"labels": [], "relationship_types": []})
        return ok(record.data())
    except Exception as exc:
        return err(str(exc))


def explain_query(query: str) -> str:
    try:
        settings = get_settings()
        with neo4j_driver() as driver:
            with driver.session(database=settings.neo4j_database) as session:
                plan = session.run(f"EXPLAIN {query}").consume().plan
        if plan is None:
            return ok({"plan": None})
        return ok({"plan": plan.__dict__ if hasattr(plan, "__dict__") else str(plan)})
    except Exception as exc:
        return err(str(exc))
