#include <iostream>
#include <queue>
#include <vector>

using namespace std;

struct Vertex {
	int id;
	int dist;
	
	bool operator<(const Vertex& other) const {
		return dist > other.dist;
	}
};

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n, s, f;
	cin >> n >> s >> f;
	s -= 1;
	f -= 1;
	vector<vector<Vertex>> graph(n);
	for (int i = 0; i < n; i++) {
		for (int j = 0; j < n; j++) {
			int dist;
			cin >> dist;
			if (dist != -1 && j != i) {
				graph[i].push_back({j, dist});
			}
		}
	}
	vector<int> dists(n, ~(1 << 31));
	dists[s] = 0;
	vector<int> visited(n, 0);
	vector<int> parent(n, -1);
	priority_queue<Vertex> heap;
	heap.push({s, 0});
	while (!heap.empty()) {
		Vertex min_vert = heap.top();
		heap.pop();
		visited[min_vert.id] = 1;
		if (min_vert.id == f) break;
		for (auto vert : graph[min_vert.id]) {
			if (visited[vert.id] == 0) {
				if (dists[vert.id] > min_vert.dist + vert.dist) {
					dists[vert.id] = min_vert.dist + vert.dist;
					parent[vert.id] = min_vert.id;
					heap.push({vert.id, dists[vert.id]});
				}
			}
		}
	}
	if (visited[f] == 0) {
		cout << -1;
	}
	else {
		vector<int> path;
		for (int i = f; i != -1; i = parent[i]) {
			path.push_back(i+1);
		}
		for (int i = path.size(); i > 0; i--) {
			cout << path[i-1] << " ";
		}
	}
}