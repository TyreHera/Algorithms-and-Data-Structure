#include <iostream>
#include <memory>
#include <vector>

using namespace std;

bool cycle(vector<vector<int>>& graph, int* color, int vertex) {
	color[vertex] = 1;
	for (int el : graph[vertex]) {
		if (color[el] == 0) {
			if (cycle(graph, color, el)) {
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
	int n;
	cin >> n;
	vector<vector<int>> graph(n);
	unique_ptr<int[]> color = make_unique<int[]>(n);
	for (int i = 0; i < n; i++) {
		int num;
		for (int j = 0; j < n; j++) {
			cin >> num;
			if (num == 1) {
				graph[i].push_back(j);
			}
		}
	}
	bool flag = false;
	for (int i = 0; i < n; i++) {
		if (color[i] == 0 && cycle(graph, color.get(), i)) {
			flag = true;
			break;
		}
	}
	if (flag) cout << 1;
	else cout << 0;
}