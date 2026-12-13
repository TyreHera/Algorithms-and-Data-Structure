#include <iostream>
#include <vector>
#include <queue>

using namespace std;

struct Vertex {
	uint64_t id;
    uint64_t dist;
	
	bool operator<(const Vertex& other) const {
		return dist > other.dist;
	}
};

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n, k;
	cin >> n >> k;
	vector<vector<Vertex>> graph(n);
	for (int i = 0; i < k; i++) {
		uint64_t city1, city2, dist;
		cin >> city1 >> city2 >> dist;
		city1--; city2--;
		graph[city1].push_back({city2, dist});
		graph[city2].push_back({city1, dist});
	}
	uint64_t a, b;
	cin >> a >> b;
	a--; b--;
	vector<uint64_t> dists(n, 9e18);
	vector<bool> visited(n, false);
	priority_queue<Vertex> heap;
	heap.push({a, 0});
	while (!heap.empty()) {
		Vertex min_vert = heap.top();
		heap.pop();
		if (visited[min_vert.id]) continue;
		visited[min_vert.id] = true;
		if (min_vert.id == b) break;
		for (auto& vert : graph[min_vert.id]) {
			if (!visited[vert.id] && dists[vert.id] > min_vert.dist + vert.dist) {
				dists[vert.id] = min_vert.dist + vert.dist;
				heap.push({vert.id, dists[vert.id]});
			}
		}
	}
	if (visited[b]) {
		cout << dists[b];
	}
	else {
		cout << -1;
	}
}