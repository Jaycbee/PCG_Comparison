import math
import networkx as nx
import matplotlib.pyplot as plt
import requests
import json
import numpy as np


def overlap_coeff(a, b):
    return

# interpolate data as needed
def normalize(array, target):
    return

# remove trends in data
def stationize(x, a, b, c):
    return a * x + b * x**2 + c  # a * np.sin(b * x) + d

def ApEn(array):
    return 0

# calculate weight by applying approximate entropy
# points are array of inclusive nodes in an edge
def weight(points, u, v):
    if len(points) == 0:
        return 1

    data = np.array([u] + points + [v],
                    dtype=[('x', int), ('y', int)])
    data.sort(order="x")

    x = data['x']
    y = data['y']

    print(f'x : {x}')
    print(f'y : {y}')
    plt.plot(x , y,  label='data')

    plt.xlabel('x')
    plt.ylabel('y')
    plt.legend()
    plt.show()

    return 1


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
        start, end = x[0], x[1]
        edge_att = G[start][end]
        edge_att['weight'] \
            = weight(edge_att['segments'], start, end)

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
    return


if __name__ == '__main__':
    run(1)
