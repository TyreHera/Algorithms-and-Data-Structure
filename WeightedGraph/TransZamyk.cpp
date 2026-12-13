#include <iostream>
#include <memory>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n;
	cin >> n;
	unique_ptr<int[]> path = make_unique<int[]>(n*n);
	for (int i = 0; i < n; i++) {
		for (int j = 0; j < n; j++) {
			int has;
			cin >> has;
			path[i*n+j] = has;
		}
	}
	
	for (int k = 0; k < n; k++) {
		for (int i = 0; i < n; i++) {
			for (int j = 0; j < n; j++) {
				if (path[i*n+j] == 0) {
					if (path[i*n+k] == 1 && path[k*n+j] == 1) {
						path[i*n+j] = 1;
					}
				}
			}
		}
	}
	
	for (int i = 0; i < n; i++) {
		for (int j = 0; j < n; j++) {
			cout << path[i*n+j] << ' ';
		}
		cout << '\n';
	}
}