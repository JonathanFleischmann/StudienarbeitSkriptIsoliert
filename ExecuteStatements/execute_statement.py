import cx_Oracle
from neo4j import GraphDatabase
import time
from itertools import islice

def oracle_execute_statement(oracle_db_connection: cx_Oracle.Connection, statement: str):
    '''
    führt das gegebene Statement auf die Datenbank aus
    am Ende wird das Ergebnis zurückgegeben
    :param oracle_db_connection: die Verbindung zur Oracle Datenbank
    :param statement: das Statement
    '''
    cursor = oracle_db_connection.cursor()
    start_time = time.time()
    try:
        cursor.execute(statement)

        # Wenn es sich um ein SELECT-Statement handelt, wird das Ergebnis zurückgegeben
        if statement.strip().upper().startswith("SELECT"):
            result = cursor.fetchall()
            if len(result) > 4:
                result = result[:4]
            result.append("...")
        elif statement.strip().upper().startswith("INSERT"):
            result = cursor.rowcount()
        else:
            result = cursor.fetchall()
            if len(result) > 4:
                result = result[:4]
            result.append("...")
        oracle_db_connection.commit()
        return result
    except cx_Oracle.DatabaseError as e:
        oracle_db_connection.rollback()
        return f"❌ Es ist ein Fehler beim Ausführen des Statements aufgetreten: {e}"
    finally:
        cursor.close()
        end_time = time.time()
        print(f"⏱️ Ausführungszeit: {end_time - start_time:.3f} Sekunden\n")

    
def neo4j_execute_statement(
    neo4j_db_driver: GraphDatabase,
    statement: str
):
    '''
    führt das gegebene Statement auf die Datenbank aus
    am Ende wird das Ergebnis zurückgegeben
    :param neo4j_db_driver: die Verbindung zur Neo4j Datenbank
    :param statement: das Statement
    '''
    session = neo4j_db_driver.session()
    start_time = time.time()
    try:
        result = session.run(statement)
        end_time = time.time()
        print(f"⏱️ Ausführungszeit: {end_time - start_time:.3f} Sekunden\n")
        records = [record.data() for record in islice(result, 5)]
        if len(records) > 4:
            records = records[:4]
            records.append("...")
        return records
    except Exception as e:
        return f"❌ Es ist ein Fehler beim Ausführen des Statements aufgetreten: {e}"
    finally:
        session.close()