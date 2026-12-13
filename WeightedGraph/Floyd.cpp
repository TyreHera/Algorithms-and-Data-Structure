#include <iostream>
#include <memory>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n, s, t;
	cin >> n >> s >> t;
	s -= 1;
	t -= 1;
	unique_ptr<int[]> dists = make_unique<int[]>(n*n);
	for (int i = 0; i < n; i++) {
		for (int j = 0; j < n; j++) {
			int dist;
			cin >> dist;
			if (dist == -1) {
				dists[i*n+j] = 1e9;
			}
			else {
				dists[i*n+j] = dist;
			}
		}
	}
	
	for (int k = 0; k < n; k++) {
		for (int i = 0; i < n; i++) {
			for (int j = 0; j < n; j++) {
				dists[i*n+j] = min(dists[i*n+j], dists[i*n+k] + dists[k*n+j]);
			}
		}
	}
	if (dists[s*n+t] == 1e9) {
		cout << -1;
	}
	else {
		cout << dists[s*n+t];
	}
}