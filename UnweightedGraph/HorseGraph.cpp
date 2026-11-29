#include <iostream>
#include <memory>
#include <vector>
#include <deque>

using namespace std;

struct Point {
	int x, y;
};

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n;
	Point point1, point2;
	cin >> n >> point1.x >> point1.y >> point2.x >> point2.y;
	int start = (point1.x - 1) * n + point1.y - 1;
	int end = (point2.x - 1) * n + point2.y - 1;
	vector<vector<int>> table(n*n);
	for (int i = 0; i < n*n; i++) {
		int x = i/n;
		int y = i - n*x;
		for (int j = 1; j <= 2; j+=1) {
			for (int k = -1; k <= 1; k+=2) {
				for (int m = -1; m <= 1; m+=2) {
					int new_x = x + k * j;
					int new_y = y + m * (3 - j);
					if ((new_x >= 0) && (new_x <= n-1)) {
						if ((new_y >= 0) && (new_y <= n-1)) {
							table[i].push_back(new_x * n + new_y);
						}
					}
				}
			}
		}
	}
	vector<int> distance(n*n, -1);
    vector<int> parent(n*n, -1);
	deque<int> q;
	q.push_back(start);
	distance[start] = 0;
	while (!q.empty()) {
		int cur = q.front();
		q.pop_front();
		if (cur == end) break;
		for (auto el : table[cur]) {
			if (distance[el] == -1) {
				distance[el] = distance[cur] + 1;
				parent[el] = cur;
				q.push_back(el);
			}
		}
	}
	q.clear();
	cout << distance[end] << '\n';
	for (int i = end; parent[i] != -1; i = parent[i]) {
		q.push_back(i);
	}
	q.push_back(start);
	while (!q.empty()) {
		int x = q.back() / n;
		int y = q.back() - n * x;
		cout << x + 1 << ' ' << y + 1 << '\n';
		q.pop_back();
	}
}