#include <iostream>
#include <memory>
#include <vector>
#include <deque>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n;
	cin >> n;
	vector<vector<int>> graph(n);
	for (int i = 0; i < n; i++) {
		int num;
		for (int j = 0; j < n; j++) {
			cin >> num;
			if (num == 1) {
				graph[i].push_back(j);
			}
		}
	}
	int vertex1, vertex2;
	cin >> vertex1 >> vertex2;
	vertex1--;
	vertex2 --;
	vector<int> distance(n, -1);
    vector<int> parent(n, -1);
	deque<int> q;
	q.push_back(vertex1);
	distance[vertex1] = 0;
	while (!q.empty()) {
		int vertex = q.front();
		q.pop_front();
		if (vertex == vertex2) break;
		for (int el : graph[vertex]) {
			if (distance[el] == -1) {
				distance[el] = distance[vertex] + 1;
				parent[el] = vertex;
				q.push_back(el);
			}
		}
	}
	if (vertex1 == vertex2) {
		cout << 0;
	}
	else if (distance[vertex2] == -1) {
		cout << -1;
	}
	else {
		q.clear();
		for (int cur = vertex2; cur != -1; cur = parent[cur]) {
			q.push_back(cur);
		}
		cout << distance[vertex2] << '\n';
		while (!q.empty()) {
			cout << q.back() + 1 << ' ';
			q.pop_back();
		}
	}
}