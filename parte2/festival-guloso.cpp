#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false); cin.tie(NULL);
    int t; cin >> t;
    while(t--) {
        int n, m; cin >> n >> m;
        vector<int> blocos(n);
        for(auto &x : blocos) cin >> x;
        sort(blocos.rbegin(), blocos.rend());

        int total = 0;
        for(int b : blocos) {
            total += m / b;
            m %= b;
        }
        cout << total << '\n';
    }
}
