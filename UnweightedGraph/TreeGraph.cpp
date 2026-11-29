#include <iostream>
#include <memory>
#include <vector>

using namespace std;

bool cycle(vector<vector<int>>& graph, int* color, int parent, int vertex) {
	color[vertex] = 1;
	for (int el : graph[vertex]) {
		if (el == parent) continue;
		if (color[el] == 0) {
			if (cycle(graph, color, vertex, el)) {
				return true;
			}
		}
		else if (color[el] == 1) {
			return true;
		}
	}
	color[vertex] = 2;
	return false;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n, m;
	cin >> n >> m;
	vector<vector<int>> graph(n);
	unique_ptr<int[]> color = make_unique<int[]>(n);
	for (int i = 0; i < m; i++) {
		int vertex1, vertex2;
		cin >> vertex1 >> vertex2;
		graph[vertex1-1].push_back(vertex2-1);
		graph[vertex2-1].push_back(vertex1-1);
	}
	bool have_cycle = cycle(graph, color.get(), -1, 0);
	bool connectivity = true;
	for (int i = 0; i < n; i++) {
		if (color[i] != 2) {
			connectivity = false;
			break;
		}
	}
	if (!have_cycle && connectivity) {
		cout << "YES\n";
	}
	else cout << "NO\n";
}
