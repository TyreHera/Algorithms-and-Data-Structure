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
	int num;
	cin >> num;
	for (int i = 0; i < num; i++) {
	int n, m, s;
	cin >> n >> m;
	vector<vector<Vertex>> graph(n);
	for (int j = 0; j < m; j++) {
		int ver1, ver2, dist;
		cin >> ver1 >> ver2 >> dist;
		graph[ver1].push_back({ver2, dist});
		graph[ver2].push_back({ver1, dist});
	}
	cin >> s;
	vector<int> dists(n, 2009000999);
	dists[s] = 0;
	vector<int> visited(n, 0);
	priority_queue<Vertex> heap;
	heap.push({s, 0});
	while (!heap.empty()) {
		Vertex min_vert = heap.top();
		heap.pop();
		visited[min_vert.id] = 1;
		for (auto vert : graph[min_vert.id]) {
			if (visited[vert.id] == 0) {
				if (dists[vert.id] > min_vert.dist + vert.dist) {
					dists[vert.id] = min_vert.dist + vert.dist;
					heap.push({vert.id, dists[vert.id]});
				}
			}
		}
	}
	for (auto dist : dists) {
		cout << dist << " ";
	}
	cout << "\n";
	}
}