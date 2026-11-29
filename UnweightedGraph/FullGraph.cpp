#include <iostream>
#include <memory>
#include <vector>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n, m;
	cin >> n >> m;
	int last_vertex = 1;
	int last_edge = 1;
	bool flag = true;
	for (int i = 0; i < m; i++) {
		int vertex, edge;
		cin >> vertex;
		cin >> edge;
		if ((vertex == last_vertex + 1 )&& (last_edge == n)) {
			last_vertex = vertex;
			last_edge = vertex;
		}
		if (vertex == last_vertex) {
			if (last_edge + 1 >= edge) {
				last_edge = edge;
			}
			else {
				flag = false;
				break;
			}
		}
		else {
			flag = false;
			break;
		}
	}
	if (flag && last_vertex + 1 >= n) {
		cout << "YES\n";
	}
	else cout << "NO\n";
}