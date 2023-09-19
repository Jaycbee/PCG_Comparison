import math
import sys
import networkx as nx
import numpy as np
import EntropyHub
import matplotlib.pyplot as plt
import requests
import json
import scipy
import osmnx as ox
from osmnx import geocode
from protrait_divergence import *

# Constants
EPSILON = sys.float_info.epsilon
N_OBSERVATIONS = 20
SIM_THRESHOLD = .5


def overlap_coeff(f, a, b):
    matches = 0
    a_length, b_length = len(a), len(b)
    bins = [0] * a_length

    for i in range(a_length):
        for j in range(b_length):
            if portrait_divergence(a[i], b[j]) <= SIM_THRESHOLD:
                matches += 1
                break

    return 1 - ((3 * matches) / (2 * a_length + matches))


def average_weight(G):
    average = 0
    weights = nx.get_edge_attributes(G, 'weight')

    for value in weights.values():
        average += value

    return average / len(weights)


def normalize(x_data, y_data):
    data = []

    for i in range(1, len(x_data)):
        data.append(math.fabs(y_data[i] - y_data[i - 1] /
                              (x_data[i] - x_data[i - 1] + EPSILON)))

    return [data[0]] + data


def pad(data, n):
    new = []
    blocks = int(n / len(data))

    for x in data:
        for _ in range(blocks):
            new.append(x)

    return [0] * (n - len(new)) + new


# calculate weight by applying approximate entropy

# 1. normalize data
# 2. pad values by interpolation so that time delay is 1
# 3. de-trend data by removing linear fit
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

def get_osm_graph(place, dist=1000):
    point = geocode(place)

    G = nx.Graph(
        ox.graph_from_point(point, network_type="drive", dist=dist)
    )

    for *_, attrs in G.edges(data=True):
        if 'geometry' in attrs:
            attrs['weight'] = weight(list(attrs['geometry'].coords))

    return G


# Retrieve procedural graph from PCG server and weight

def get_pcg_graph(segments=2000):
    # create undirected graph
    print(segments)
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
    for start, end, edge_att in G.edges(data=True):
        edge_att['weight'] \
            = weight([start] + edge_att['included'] + [end])

    return G


# QOverlap vs. #Generations
# uses threshold
def test1(pool, n, trials):
    y_data = []

    for _ in range(trials):
        generated = []
        # generate pcg pool
        for i in range(n):
            generated.append(get_pcg_graph())
        y_data.append(overlap_coeff(pool, generated))
    test2(pool,n)
    return y_data


# Frequency of Network type
# pool = real networks
# n = number of pcg networks
def test2(pool, n):
    frequency_t = [0] * len(pool)

    for _ in range(n):
        highest = 0
        winner_index = -1
        generated = get_pcg_graph()

        for i, rg in enumerate(pool):
            similarity = portrait_divergence(generated, rg)

            if (similarity <= SIM_THRESHOLD) and (similarity > highest):
                highest = similarity
                winner_index = i

        if winner_index != -1:
            frequency_t[winner_index] += 1

    return frequency_t


# Average entropy vs. Network size
# Each generation increases size by 1 starting at 100
def test3(n):
    segment_count = []
    averages = []

    for i in range(1, n):
        x = 125 + 100 * i
        G = get_pcg_graph(x)

        segment_count.append(x)
        averages.append(average_weight(G))

    return segment_count, averages


def get_pool(places):
    pool = []

    for place in places:
        pool.append(get_osm_graph(place))

    return pool

# 25 real vs. n generated networks
def run(pool):

    # Graph 3
    #plt.plot(*test3(60))
    #plt.xlabel("#Segments")
    #plt.ylabel("Average Entropy")
    #plt.show()


    pool = get_pool(["Tucson, AZ, USA", "Albuquerque, NM, USA", "New Orleans, LA, USA"])

    print(test1(pool, 10, 1))
    #print(test2(pool, 10))
    return
# 4 6 0

if __name__ == '__main__':
    run(1)
