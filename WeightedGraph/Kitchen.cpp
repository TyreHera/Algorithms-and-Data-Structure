#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n, m;
	cin >> n >> m;
	vector<long long> dists(n*n, 1e9);
	for (int i = 0; i < n; i++) {
		dists[i*n+i] = 0;
	}
	for (int i = 0; i < m; i++) {
		int ver1, ver2, dist;
		cin >> ver1 >> ver2 >> dist;
		ver1--; ver2--;
		dists[ver1*n+ver2] = dist;
		dists[ver2*n+ver1] = dist;
	}
	for (int k = 0; k < n; k++) {
		for (int i = 0; i < n; i++) {
			for (int j = 0; j < n; j++) {
				dists[i*n+j] = min(dists[i*n+j], dists[i*n+k] + dists[k*n+j]);
			}
		}
	}
	long long min_max_dist = 9e18;
	int ind;
	for (int i = 0; i < n; i++) {
		long long cur_max_dist = 0;
		for (int j = 0; j < n; j++) {
			cur_max_dist = max(cur_max_dist, dists[i*n+j]);
		}
		if (min_max_dist > cur_max_dist) {
			min_max_dist = cur_max_dist;
			ind = i;
		}
	}
	cout << ind+1;
}