import copy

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
    def get_cammino_minimo_nx(self, soglia):
        H = nx.Graph() # grafo con solo gli archi con peso > soglia
        for u, v, d in self.G.edges(data=True):
            if d["weight"] > soglia:
                H.add_edge(u, v, weight=d["weight"])

        peso_migliore = float('inf')
        cammino_migliore = []
        for s in list(H.nodes()): # ricerco i cammini per ogni nodo di H e verso ogni altro nodo di H
            pesi, cammini = nx.single_source_dijkstra(H, s)
            for t, cammino in cammini.items():
                peso = pesi[t]
                # il metodo di nx trova i cammini minimi senza contare quanti archi ha
                if len(cammino) == 2:
                    w = H[s][t]["weight"]
                    H.remove_edge(s, t)
                    try:
                        peso, cammino = nx.single_source_dijkstra(H, s, target=t)
                    except nx.NetworkXNoPath: # se non esiste il cammino reimposta il cammino come lista vuota
                        cammino = []
                    H.add_edge(s, t, weight=w)
                if len(cammino) > 2 and peso < peso_migliore:
                    peso_migliore = peso
                    cammino_migliore = cammino
        return cammino_migliore, peso_migliore

    def get_cammino_minimo_ricorsione(self, soglia):
        self._migliore = []
        self._peso_minimo = float('inf')
        for n in self.G.nodes():
            self._ricorsione([n], 0, soglia)
        return self._migliore, self._peso_minimo

    def _ricorsione(self, parziale, peso, soglia):
        if len(parziale) > 2 and peso < self._peso_minimo:
            self._migliore = copy.deepcopy(parziale)
            self._peso_minimo = peso

        ultimo = parziale[-1]
        for vicino in self.G.neighbors(ultimo):
            w = self.G[ultimo][vicino]["weight"]
            if vicino not in parziale and w > soglia:
                parziale.append(vicino)
                self._ricorsione(parziale, peso + w, soglia)
                parziale.pop()


