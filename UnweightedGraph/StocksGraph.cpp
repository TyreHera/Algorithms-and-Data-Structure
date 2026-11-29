#include <iostream>
#include <memory>
#include <vector>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
	int n;
	cin >> n;
	unique_ptr<int[]> matrix = make_unique<int[]>(n*n);
	vector<int> istock(n);
	for (int i = 0; i < n; i++) {
		istock[i] = 1;
	}
	vector<int> stock;
	for (int i = 0; i < n; i++) {
		bool flag = true;
		for (int j = 0; j < n; j++) {
			cin >> matrix[i*n+j];
			if (matrix[i*n+j] == 1) {
				istock[j] = 0;
				flag = false;
			}
		}
		if (flag) {
			stock.push_back(i+1);
		}
	}
	int len_istock = 0;
	for (int el : istock) {
		if (el == 1) {
			len_istock += 1;
		}
	}
	cout << len_istock << '\n';
	for (int i = 0; i < n; i++) {
		if (istock[i] == 1) {
			cout << i + 1 << '\n';
		}
	}
	cout << stock.size() << '\n';
	for (int el : stock) {
		cout << el << '\n';
	}
}