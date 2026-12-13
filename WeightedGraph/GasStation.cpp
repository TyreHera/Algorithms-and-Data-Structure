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
	int n, m;
	cin >> n;
	vector<int> price(n);
	vector<vector<Vertex>> graph(n);
	for (int i = 0; i < n; i++) {
		cin >> price[i];
	}
	cin >> m;
	for (int i = 0; i < m; i++) {
		int ver1, ver2;
		cin >> ver1 >> ver2;
		graph[ver1-1].push_back({ver2-1, price[ver1-1]});
		graph[ver2-1].push_back({ver1-1, price[ver2-1]});
	}
	vector<int> dists(n, ~(1 << 31));
	dists[0] = 0;
	vector<int> visited(n, 0);
	priority_queue<Vertex> heap;
	heap.push({0, 0});
	while (!heap.empty()) {
		Vertex min_vert = heap.top();
		heap.pop();
		visited[min_vert.id] = 1;
		if (min_vert.id == n-1) break;
		for (auto vert : graph[min_vert.id]) {
			if (visited[vert.id] == 0) {
				if (dists[vert.id] > min_vert.dist + vert.dist) {
					dists[vert.id] = min_vert.dist + vert.dist;
					heap.push({vert.id, dists[vert.id]});
				}
			}
		}
	}
	if (visited[n-1] == 0) {
		cout << -1;
	}
	else {
		cout << dists[n-1];
	}
}