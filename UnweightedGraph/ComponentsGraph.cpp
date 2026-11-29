#include <iostream>
#include <memory>
#include <vector>

using namespace std;

int dep_dfs(vector<vector<int>>& graph, int* visited, int vertex) {
	int s = 1;
	visited[vertex] = 1;
	for (int el : graph[vertex]) {
		if (visited[el] == 0) {
			visited[el] = 1;
			s += dep_dfs(graph, visited, el);
		}
	}
	return s;
}

void print_dfs(vector<vector<int>>& graph, int* visited, int vertex) {
	visited[vertex] = 1;
	cout << vertex+1 << ' ';
	for (int el : graph[vertex]) {
		if (visited[el] == 0) {
			visited[el] = 1;
			print_dfs(graph, visited, el);
		}
	}
}
int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n, m;
	cin >> n >> m;
	vector<vector<int>> graph(n);
	unique_ptr<int[]> visited1 = make_unique<int[]>(n);
	unique_ptr<int[]> visited2 = make_unique<int[]>(n);
	for (int i = 0; i < m; i++) {
		int vertex1, vertex2;
		cin >> vertex1 >> vertex2;
		graph[vertex1-1].push_back(vertex2-1);
		graph[vertex2-1].push_back(vertex1-1);
	}
	vector<int> components;
	for (int i = 0; i < n; i++) {
		if (!visited1[i]) {
			components.push_back(dep_dfs(graph, visited1.get(), i));
		}
	}
	cout << components.size() << '\n';
	int k = 0;
	for (int i = 0; i < n; i++) {
		if (!visited2[i]) {
			cout << components[k] << '\n';
			k += 1;
			print_dfs(graph, visited2.get(), i);
            cout << '\n';
		}
	}
}