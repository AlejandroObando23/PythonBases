from neo4j import GraphDatabase
import config

_driver = None

def get_driver():
    global _driver
    if _driver is None:
        _driver = GraphDatabase.driver(
            config.NEO4J_URI,
            auth=(config.NEO4J_USER, config.NEO4J_PASSWORD)
        )
    return _driver

def close_driver(e=None):
    global _driver
    if _driver is not None:
        _driver.close()
        _driver = None

def run_query(query, parameters=None):
    driver = get_driver()
    with driver.session() as session:
        result = session.run(query, parameters)
        # Returns a list of records as dicts
        return [record.data() for record in result]

def verify_connection():
    try:
        driver = get_driver()
        driver.verify_connectivity()
        return True
    except Exception as e:
        print(f"Neo4j connection error: {e}")
        return False
