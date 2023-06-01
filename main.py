import math

import networkx as nx
import osmnx as ox
import matplotlib.pyplot as plt
import requests
import json


# calculate weight by performing sinusoidal fitting
def weight(points):
    return 1

# Perturbs all graphs in a list -> list of perturbed graphs
def generate_perturbation(graph=None):
    return nx.Graph()

def generate_random():
    return nx.Graph()

# Get real graphs from geocoded data -> Corresponding list with graphs
def get_osm_graph(place=None):
    G = ox.graph_from_place("Piedmont, California, USA", network_type="drive")
    fig, ax = ox.plot_graph(G)

    return G

# Retrieve n graphs from PCG server -> list with graphs
def get_pcg_graph(segments=4000):
    # create undirected graph
    G = nx.Graph()

    # get edge list from PCG server
    response = requests.get('http://127.0.0.1:8080/compute',  {"SEGMENT_COUNT_LIMIT": segments})
    edge_list = json.loads(response.content)

    # add edges into graph
    for edge in edge_list:
        u = (math.floor(edge['u']['x']), math.floor(edge['u']['y']))
        v = (math.floor(edge['v']['x']), math.floor(edge['v']['y']))

        G.add_node(u, pos=u)
        G.add_node(v, pos=v)

        if u != v:
            G.add_edge(u, v)

    # merge degree 2 edges
    nx.set_edge_attributes(G, [], 'segments')
    queue = list(G)

    while len(queue) > 0:
        n = queue.pop()

        if G.degree(n) == 2:
            left = list(G.edges(n))[0][1]
            right = list(G.edges(n))[1][1]

            al = G[n][left]['segments']
            ar = G[n][right]['segments']

            G.add_edge(left, right, segments=al + ar + [n])
            G.remove_node(n)

            # add as candidates into queue
            queue.append(left)
            queue.append(right)

    # weight network based on sinusoidal fitting
    nx.set_edge_attributes(G, 1, 'weight')

    for x in nx.get_edge_attributes(G, 'segments'):
        edge = G[x[0]][x[1]]
        edge['weight'] \
            = weight(edge['segments'])

    return G


# attempt to replace a graph with g
# if success it also adds kicked off element to bottom of queue
def replace(search, g):
    return


# return a random subset of real environments
def random_environments(n):
    return [] * n

def run(n):

    r = random_environments(n)

    A = [] * n
    B = [] * n
    C = [] * n

    # populate lists with generated and real network graphs
    for i in range(n):

        # retrieve/generate graphs
        real = get_osm_graph(r[i])
        procedural = get_pcg_graph()

        perturbation = generate_perturbation(real)
        random = generate_random()

        # add bestMatch attribute
        procedural.graph.update({'bestMatch': 0})
        random.graph.update({'bestMatch': 0})
        perturbation.graph.update({'bestMatch': 0})

        # add to our list
        A[i] = procedural
        B[i] = random
        C[i] = perturbation

        real.graph.update({'location': r[i]})
        r[i] = real

    # optimize A, B, and C
    # [i][PortraitD]

    while len(r) > 0:
        graph = r.pop()

        replace(A, graph)
        replace(B, graph)
        replace(C, graph)

    # gather data/statistics on sample population

    return



if __name__ == '__main__':
    run(1)


