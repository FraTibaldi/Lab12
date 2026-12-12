import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self._lista_nodi = []
        self._dizionario_magazzini = {}

        self.G = nx.Graph()


    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self._lista_nodi = DAO.get_all_nodi() # prende i nodi dal dao che li prende dal database (prende tutti i magazzini)
        for magazzino in self._lista_nodi:
            self._dizionario_magazzini[magazzino.id] = magazzino
        # non aggiungo i nodi ora ma li faccio aggiungere automaticamente quando inserisco gli archi. In questo modo
        # non ho più nodi di quelli collegati
        rotte = DAO.get_all_rotte(year, self._dizionario_magazzini) # prende le rotte dal dao che le chiede al database (prende solo le rotte fino all'anno indicato)
        for rotta in rotte:
            fattore_strada = 1
            if rotta.tipo_strada == "autostrada":
                fattore_strada = 1
            elif rotta.tipo_strada == "statale":
                fattore_strada = 1.5
            elif rotta.tipo_strada == "sterrata":
                fattore_strada = 2
            peso = round(rotta.distanza * fattore_strada, 2)
            self.G.add_edge(rotta.magazzino1, rotta.magazzino2, weight = peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        min_p = float('inf')
        max_p = -1
        for arco in self.G.edges(data = True):
            if arco[2]["weight"] < min_p:
                min_p = arco[2]["weight"]
            if arco[2]["weight"] > max_p:
                max_p = arco[2]["weight"]
        return min_p, max_p

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori = 0
        maggiori = 0
        for arco in self.G.edges(data=True):
            if arco[2]["weight"] < soglia:
                minori += 1
            else:
                maggiori += 1
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
