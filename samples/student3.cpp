#include <iostream>
#include <vector>
#include <climits>
using namespace std;

struct Edge {
    int from, to, weight;
};

void bellmanFord(int nodes, vector<Edge>& edges, int source) {
    vector<int> dist(nodes, INT_MAX);
    dist[source] = 0;

    for (int i = 0; i < nodes - 1; i++) {
        for (Edge e : edges) {
            if (dist[e.from] != INT_MAX && dist[e.from] + e.weight < dist[e.to]) {
                dist[e.to] = dist[e.from] + e.weight;
            }
        }
    }

    bool hasNegativeCycle = false;
    for (Edge e : edges) {
        if (dist[e.from] != INT_MAX && dist[e.from] + e.weight < dist[e.to]) {
            hasNegativeCycle = true;
        }
    }

    if (hasNegativeCycle) {
        cout << "Graph contains a negative weight cycle" << endl;
        return;
    }

    for (int i = 0; i < nodes; i++) {
        cout << "Shortest distance to node " << i << " = " << dist[i] << endl;
    }
}

int main() {
    int nodeCount = 5;
    vector<Edge> edgeList;

    edgeList.push_back({0, 1, 4});
    edgeList.push_back({0, 2, 1});
    edgeList.push_back({2, 1, 2});
    edgeList.push_back({1, 3, 1});
    edgeList.push_back({2, 3, 5});
    edgeList.push_back({3, 4, 3});

    bellmanFord(nodeCount, edgeList, 0);

    return 0;
}