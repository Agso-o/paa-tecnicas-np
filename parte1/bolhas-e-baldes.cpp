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
    int n;
    while(cin >> n) {
        if(n == 0) break;
        int mov = 0;
        vi num(n); 
        for(auto &x : num) cin >> x;
        function <vi(int, int)> merge = [&](int l, int r) -> vi {
            if(l == r) return vi(1) = {num[l]};

            int mid = (l + (r-l)/2);
            vi esq = merge(l, mid); 
            vi dir = merge(mid+1, r);

            esq.emplace_back(INF);
            dir.emplace_back(INF);

            vi ans(r-l+1);
            int pesq = 0, pdir = 0;
            for(int i = 0; i < (r-l)+1; i++) {
                if(esq[pesq] > dir[pdir]) {
                    mov += (esq.size() - pesq -1);
                    ans[i] = dir[pdir];
                    pdir++;
                } else {
                    ans[i] = esq[pesq];
                    pesq++;
                }
            }

            return ans;
        }; 

        merge(0, n-1);
        cout << (mov%2 ? "Marcelo" : "Carlos" ) << endl;
    }
}
