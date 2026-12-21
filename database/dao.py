from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO
    # prende dal database tutti i magazzini nella tabella magazzino
    @staticmethod
    def get_all_nodi():
        connection = DBConnect.get_connection()
        cursor = connection.cursor(dictionary=True)
        query = """SELECT * FROM magazzino"""
        cursor.execute(query)
        result = []
        for row in cursor:
            m = Magazzino(**row)
            result.append(m)
        cursor.close()
        connection.close()
        return result

    # prende le rotte dalla tabella rotta e le aggiunge alla lista solo se rotta.anno < year
    @staticmethod
    def get_all_rotte(year, dizionario_magazzini):
        connection = DBConnect.get_connection()
        cursor = connection.cursor(dictionary=True)
        query = """SELECT * FROM rotta"""
        cursor.execute(query)
        result = []
        for row in cursor:
            anno = row["anno"]
            id_rotta = row["id"]
            magazzino1 = dizionario_magazzini[row["id_magazzino1"]]
            magazzino2 = dizionario_magazzini[row["id_magazzino2"]]
            distanza = float(row["distanza"])
            tipo_strada = row["tipo_strada"]
            if anno <= year:
                rotta = Rotta(id_rotta, magazzino1, magazzino2, distanza, tipo_strada, anno)
                result.append(rotta)
        cursor.close()
        connection.close()
        return result
