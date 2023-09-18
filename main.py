import math
import sys

import EntropyHub
import networkx as nx
import matplotlib.pyplot as plt
import requests
import json
import numpy as np
import scipy
import osmnx as ox
from protrait_divergence import divergence


EPSILON = sys.float_info.epsilon
N_OBSERVATIONS = 20


def overlap_coeff(a, b, c):
    return 1 - (3 * c)/(2 * len(a) + len(b))


def average_weight(G):
    average = 0
    weights = nx.get_edge_attributes(G, 'weight')

    for value in weights.values():
        average += value

    return average/len(weights)


def normalize(x_data, y_data):
    data = []

    for i in range(1, len(x_data)):
        data.append(math.fabs(y_data[i] - y_data[i-1] /
                              (x_data[i] - x_data[i-1] + EPSILON)))

    return [data[0]] + data


def pad(data, n):
    new = []
    blocks = int(n/len(data))

    for x in data:
        for _ in range(0, blocks):
            new.append(x)

    return [0] * (n-len(new)) + new


# calculate weight by applying approximate entropy

# 1. normalize data
# 2. pad values by interpolation so that time delay is 1
# 3. detrend data by removing linear fit
# 4. use ApEn (m = 2, r = ?) to weight

def weight(points):
    # order and label data
    data = np.array(points, dtype=[('x', int), ('y', int)])
    data.sort(order="x")

    x_data = data['x']
    y_data = data['y']

    y_data = pad(scipy.signal.detrend(
        normalize(x_data, y_data)
    ), N_OBSERVATIONS)

    return EntropyHub.ApEn(y_data)[0][-1]


# Retrieve real graph from OSM and weight

def get_osm_graph(place="Piedmont, California, USA"):
    # get the street network, with retain_all=True to retain all the disconnected islands' networks
    G = nx.Graph(ox.graph_from_place(place, network_type="drive", retain_all=True))
    nx.set_edge_attributes(G, 0, 'weight')

    for u, v, attrs in G.edges(data=True):
        if 'geometry' in attrs:

            G[u][v]['weight'] = weight(
                list(attrs['geometry'].coords)
            )

    return G


# Retrieve procedural graph from PCG server and weight

def get_pcg_graph(segments=2000):
    # create undirected graph
    G = nx.Graph()

    # get edge list from PCG server
    response = requests.get('http://127.0.0.1:8080/compute', {
        "SEGMENT_COUNT_LIMIT": segments
    })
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
    # add removed points to list of included points
    nx.set_edge_attributes(G, [], 'included')
    queue = list(G)

    while len(queue) > 0:
        curr_node = queue.pop()

        if G.degree(curr_node) == 2:
            left_node = list(G.edges(curr_node))[0][1]
            right_node = list(G.edges(curr_node))[1][1]

            al = G[curr_node][left_node]['included']
            ar = G[curr_node][right_node]['included']

            G.add_edge(left_node, right_node, included=(al + ar + [curr_node]))
            G.remove_node(curr_node)

            # add as candidates into queue
            queue.append(left_node)
            queue.append(right_node)

    # weight network based on approximate entropy
    nx.set_edge_attributes(G, 0, 'weight')

    for edge in nx.get_edge_attributes(G, 'included'):
        start, end = edge[0], edge[1]
        edge_att = G[start][end]

        edge_att['weight'] \
            = weight([start] + edge_att['included'] + [end])

    return G


# QOverlap vs. #Generations
# uses threshold
def test1(n):

    G1 = get_pcg_graph()
    G2 = get_pcg_graph()

    print("Graph 1: ", G1, average_weight(G1))
    print("Graph 2: ", G2, average_weight(G2))
    print(divergence.portrait_divergence(G1, G2))

    nx.draw_networkx_edges(G1, pos=nx.get_node_attributes(G1,'pos'))
    plt.savefig("pcg_network1.png")
    plt.close()

    nx.draw_networkx_edges(G2, pos=nx.get_node_attributes(G2,'pos'))
    plt.savefig("pcg_network2.png")
    plt.close()

    return


# Frequency of Network type
def test2(n):

    G1 = get_pcg_graph()
    G2 = get_osm_graph()

    random = nx.barabasi_albert_graph(1000, 2)
    print(average_weight(G1), average_weight(G2))

    print(divergence.portrait_divergence(G1, G2))
    print(divergence.portrait_divergence(random, G2))

    G = ox.graph_from_place("Piedmont, California, USA", network_type="drive")
    fig, ax = ox.plot_graph(G)

    # plt.savefig("pcg_network.png")
    return


# Total entropy vs. Network size
# Each generation increase size by 1
def test3(n):
    ox.config(use_cache=True, log_console=True)

    G = get_pcg_graph()
    nx.draw_networkx_edges(G, pos=G.edges)
    plt.savefig("pcg_network.png")
    return


# 25 real vs. n generated networks
def run(pool):
    #test1(5)


    return


if __name__ == '__main__':
    run(1)
