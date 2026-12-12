from model.model import Model

model = Model()
model.build_weighted_graph(1980)
print(model.G.number_of_edges())
