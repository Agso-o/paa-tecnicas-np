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
    int n; cin >> n;
    vi inimigo(n), amigo(n);
    for(auto &x : inimigo) cin >> x;
    for(auto &x : amigo) cin >> x;

    sort(ALL(amigo));

    int ans = 0;
    do {
        int vitorias = 0;
        for(int i = 0; i < n; i++)
            if(amigo[i] > inimigo[i])
                vitorias++;
        ans = max(ans, vitorias);
    } while(next_permutation(ALL(amigo)));

    cout << ans << endl;
}
