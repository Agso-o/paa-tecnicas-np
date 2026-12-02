#include <bits/stdc++.h>
using namespace std;

#define op ios::sync_with_stdio(false); cin.tie(NULL);
#define INF 0x3f3f3f3f
#define int long long
#define pii pair<int,int>
#define vi vector<int>
#define mkp make_pair
#define f first
#define s second
#define endl '\n'

#define dbg(x) cout << #x << " -> " << x << endl;
#define dbgv(x) cout << #x << endl; for(auto y : x) cout << y << " "; cout << endl;
#define ALL(x) (x).begin(), (x).end()

const int MAXN = 1e6+5;
const int MOD = 1e9+7;

signed main() { op
    int t, n, m; cin >> t;
    vi estatuas(30);

    function <int(int)> solve = [&](int valor) -> int {
        if(valor == 0) return 0;
        if(valor < 0) return INF;

        int res = INF;
        for(int i = 0; i < n; i++) {
            int sub = solve(valor - estatuas[i]);
            if(sub != INF)
                res = min(res, sub + 1);
        }
        return res;
    };

    while(t--) {
        int m; cin >> n >> m;
        for(int i = 0; i < n; i++) cin >> estatuas[i];
        cout << solve(m) << endl;
    }
}
