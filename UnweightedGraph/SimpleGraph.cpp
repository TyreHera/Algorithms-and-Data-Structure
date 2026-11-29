#include <iostream>
#include <memory>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n;
	bool flag = true;
	cin >> n;
	unique_ptr<int[]> matrix = make_unique<int[]>(n*n);
	for (int i = 0; i < n; i++) {
		for (int j = 0; j < n; j++) {
			cin >> matrix[i*n+j];
		}
		if (matrix[i*n+i] != 0) {
			flag = false;
			break;
		}
	}
	if (flag) {
		for (int i = 0; i < n; i++) {
			for (int j = i; j < n; j++) {
				if (matrix[i*n+j] != matrix[j*n+i]) {
					flag = false;
					goto end;
				}
			}
		}
		end:
		1;
	}
	if (!flag) cout << "NO\n";
	else cout << "YES\n";
}