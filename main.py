import math
import sys

import EntropyHub
import networkx as nx
import matplotlib.pyplot as plt
import requests
import json
import numpy as np
import scipy


EPLISON = sys.float_info.epsilon
def overlap_coeff(a, b):
    return

# interpolate data as needed


def normalize(x_data, y_data):
    data = []

    for i in range(1, len(x_data)):
        data.append(math.fabs(y_data[i]-y_data[i-1]/
                    (x_data[i]-x_data[i-1] + EPLISON)))

    print(data)
    return [data[0]] + data

# remove trends in data


def pad(data, n):
    new = []
    blocks = int(n/len(data))

    for x in data:
        for _ in range(0, blocks):
            new.append(x)

    return [0] * (n-len(new)) + new


def ApEn(array):
    EntropyHub.ApEn()
    return 0


# calculate weight by applying approximate entropy

# 1. take first difference
# 2. pad values by interpolation so that time delay is 1
# 3. use ApEn (m = 2, r = ?)

def weight(points, u, v):
    SIZE = 300
    # order and label data
    data = np.array([u] + points + [v],
                    dtype=[('x', int), ('y', int)])
    data.sort(order="x")

    x_data = data['x']
    y_data = data['y']

    print(y_data)
    plt.plot(x_data, y_data, label='original')
    plt.xlabel('x')
    plt.ylabel('y')
    plt.legend()
    plt.show()

    y_data = pad(scipy.signal.detrend(
        normalize(x_data,y_data)
    ), SIZE)
    x_data = np.linspace(1, SIZE, SIZE)


    print(EntropyHub.ApEn(y_data)[0][-1])
    #print(f'x : {x_data}')
    #print(f'y : {y_data}')

    plt.plot(x_data, y_data, label='no trend')
    plt.xlabel('x')
    plt.ylabel('y')
    plt.legend()
    plt.show()

    return EntropyHub.ApEn(y_data)[0][-1]


# Get real graphs from geocoded data -> Corresponding list with graphs

def get_osm_graph(place=None):
    G = nx.read_graphml("data/Greenmound.graphml")
    print(G.number_of_edges())
    nx.draw(G)
    plt.savefig("filenamef.png")
    # osmnx.basic_stats(G)
    # osmnx.plot_graph(G)
    # os.system("wsl osmium")
    return G


# Retrieve n graphs from PCG server -> list with graphs

def get_pcg_graph(segments=4000):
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
            = weight(edge_att['included'], start, end)

    return G


def test1(n):
   # QOverlap vs. #Generations
   # uses threshold

   G = get_pcg_graph()
   nx.draw_networkx_edges(G, pos=G.edges)
   plt.savefig("pcg_network.png")
   return

def test2(n):
    #Frequency of Network type
    G = get_pcg_graph()
    nx.draw_networkx_edges(G, pos=G.edges)
    plt.savefig("pcg_network.png")
    return


def test3(n):
    # Total entropy vs. Network size
    # Each generation increase size by 1
    G = get_pcg_graph()
    nx.draw_networkx_edges(G, pos=G.edges)
    plt.savefig("pcg_network.png")
    return


def run(pool):
    # 25 real vs. n generated networks
    test1(5)
    return


if __name__ == '__main__':
    run(1)
