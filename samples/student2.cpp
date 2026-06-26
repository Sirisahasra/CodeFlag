#include <iostream>
#include <vector>
#include <queue>
#include <climits>
using namespace std;

// computes shortest distances from source using Dijkstra's algorithm
vector<int> shortestPath(int numNodes, vector<vector<pair<int, int>>>& graph, int source) {
    // initialize all distances as infinity
    vector<int> distance(numNodes, INT_MAX);
    distance[source] = 0;

    // min-heap to always pick the closest unvisited node
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<pair<int, int>>> minHeap;
    minHeap.push({0, source});

    while (!minHeap.empty()) {
        int currentDist = minHeap.top().first;
        int currentNode = minHeap.top().second;
        minHeap.pop();

        // skip if we already found a better path
        if (currentDist > distance[currentNode]) continue;

        for (auto neighbor : graph[currentNode]) {
            int nextNode = neighbor.first;
            int edgeWeight = neighbor.second;

            if (distance[currentNode] + edgeWeight < distance[nextNode]) {
                distance[nextNode] = distance[currentNode] + edgeWeight;
                minHeap.push({distance[nextNode], nextNode});
            }
        }
    }

    return distance;
}

int main() {
    int totalNodes = 5;
    vector<vector<pair<int, int>>> graph(totalNodes);

    graph[0].push_back({1, 4});
    graph[0].push_back({2, 1});
    graph[2].push_back({1, 2});
    graph[1].push_back({3, 1});
    graph[2].push_back({3, 5});
    graph[3].push_back({4, 3});

    vector<int> answer = shortestPath(totalNodes, graph, 0);

    for (int i = 0; i < totalNodes; i++) {
        cout << "Distance to " << i << " is " << answer[i] << endl;
    }

    return 0;
}