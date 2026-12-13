#include <iostream>
#include <memory>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n;
	cin >> n;
	unique_ptr<int[]> dists = make_unique<int[]>(n*n);
	for (int i = 0; i < n; i++) {
		for (int j = 0; j < n; j++) {
			int dist;
			cin >> dist;
			dists[i*n+j] = dist;
		}
	}
	
	for (int k = 0; k < n; k++) {
		for (int i = 0; i < n; i++) {
			for (int j = 0; j < n; j++) {
				dists[i*n+j] = min(dists[i*n+j], dists[i*n+k] + dists[k*n+j]);
			}
		}
	}
	
	bool has_neg_cycle = false;
	for (int i = 0; i < n; i++) {
		if (dists[i*n+i] < 0) {
			has_neg_cycle = true;
			break;
		}
	}
	if (has_neg_cycle) {
		cout << -1;
	}
	else {
		int min_dist = ~(1 << 31);
		for (int i = 0; i < n; i++) {
			for (int j = 0; j < n; j++) {
				if (i == j) continue;
				if (min_dist > dists[i*n+j]) {
					min_dist = dists[i*n+j];
				}
			}
		}
		cout << min_dist;
	}
}