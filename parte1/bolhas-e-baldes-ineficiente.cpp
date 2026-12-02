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
        vi num(n);
        for(auto &x : num) cin >> x;

        int mov = 0;
        for(int i = 0; i < n; i++)
            for(int j = 0; j < n-i-1; j++)
                if(num[j] > num[j+1]) {
                    swap(num[j], num[j+1]);
                    mov++;
                }

        cout << (mov%2 ? "Marcelo" : "Carlos") << endl;
    }
}