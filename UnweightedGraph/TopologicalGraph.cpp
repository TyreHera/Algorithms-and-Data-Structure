#include <iostream>
#include <memory>
#include <vector>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n, m;
	cin >> n >> m;
	unique_ptr<int[]> edges = make_unique<int[]>(2*m);
	for (int i = 0; i < m; i++) {
		cin >> edges[2*i] >> edges[2*i+1];
	}
	unique_ptr<int[]> per = make_unique<int[]>(n);
	for (int i = 0; i < n; i++) {
		int ind;
		cin >> ind;
		per[ind-1] = i;
	}
	bool flag = true;
	for (int i = 0; i < m; i++) {
		if (per[edges[2*i]-1] >= per[edges[2*i+1]-1]) {
			flag = false;
			break;
		}
	}
	if (flag) cout << "YES";
	else cout << "NO";
}