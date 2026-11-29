#include <iostream>
#include <memory>
#include <vector>

using namespace std;

int dfs(vector<vector<int>>& graph, int* visited, int vertex) {
	int s = 1;
	visited[vertex] = 1;
	for (int el : graph[vertex]) {
		if (visited[el] == 0) {
			visited[el] = 1;
			s += dfs(graph, visited, el);
		}
	}
	return s;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n, m;
	cin >> n >> m;
	vector<vector<int>> graph(n);
	unique_ptr<int[]> visited = make_unique<int[]>(n);
	for (int i = 0; i < n; i++) {
		int num;
		for (int j = 0; j < n; j++) {
			cin >> num;
			if (num == 1) {
				graph[i].push_back(j);
			}
		}
	}
	cout << dfs(graph, visited.get(), m-1);
}