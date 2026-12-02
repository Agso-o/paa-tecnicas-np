#include <bits/stdc++.h>
using namespace std;

#define op ios::sync_with_stdio(false); cin.tie(NULL);
#define INF 0x3f3f3f3f
//#define int long long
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
    int t; cin >> t;

    vi dp(MAXN);

    while(t--) {
        int n, m; cin >> n >> m;
        vi estatuas(n);
        for(auto &x : estatuas) cin >> x;

        sort(ALL(estatuas));
        estatuas.erase(unique(ALL(estatuas)), estatuas.end());

        int maior = estatuas.back(), extra = 0;
        if(1LL * m > 1LL * maior * maior) {
            extra = (m - maior * maior) / maior;
            m -= extra * maior;
        }

        fill(dp.begin(), dp.begin() + m + 1, INF);
        dp[0] = 0;
        for(int b : estatuas) {
            for(int v = b; v <= m; v++) {
                dp[v] = min(dp[v], dp[v-b] + 1);
            }
        }

        cout << dp[m] + extra << endl;
    }
}
