#include <iostream>
#include <queue>
#include <vector>

using namespace std;

struct Vertex {
    int id;
    int time;

    bool operator<(const Vertex& other) const {
        return time > other.time;
    }
};

struct Bus {
    int to;
    int t_dep;
    int t_arr;
};

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    int n, d, v, r;
    cin >> n >> d >> v >> r;
    d -= 1;
    v -= 1;
    vector<vector<Bus>> graph(n);
    for (int i = 0; i < r; i++) {
        int u, t_dep, w, t_arr;
        cin >> u >> t_dep >> w >> t_arr;
        graph[u - 1].push_back({w - 1, t_dep, t_arr});
    }
    vector<int> dists(n, ~(1 << 31));
    dists[d] = 0;
    vector<int> visited(n, 0);
    priority_queue<Vertex> heap;
    heap.push({d, 0});
    while (!heap.empty()) {
        Vertex min_vert = heap.top();
        heap.pop();
        if (visited[min_vert.id]) continue;
        visited[min_vert.id] = 1;
        if (min_vert.id == v) break;
        for (const auto& bus : graph[min_vert.id]) {
            if (!visited[bus.to] && min_vert.time <= bus.t_dep) {
                if (dists[bus.to] > bus.t_arr) {
                    dists[bus.to] = bus.t_arr;
                    heap.push({bus.to, dists[bus.to]});
                }
            }
        }
    }
    if (!visited[v]) {
        cout << -1 << '\n';
    } else {
        cout << dists[v] << '\n';
    }
}
