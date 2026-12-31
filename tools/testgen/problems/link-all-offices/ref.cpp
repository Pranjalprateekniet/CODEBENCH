#include <numeric>
#include <vector>
class Solution {
    std::vector<int> parent;
    int find(int x) {
        while (parent[x] != x) { parent[x] = parent[parent[x]]; x = parent[x]; }
        return x;
    }

public:
    int linkOffices(int n, std::vector<std::vector<int>>& cables) {
        if ((int)cables.size() < n - 1) return -1;
        parent.assign(n, 0);
        std::iota(parent.begin(), parent.end(), 0);
        int groups = n;
        for (auto& c : cables) {
            int ra = find(c[0]), rb = find(c[1]);
            if (ra != rb) { parent[ra] = rb; groups--; }
        }
        return groups - 1;
    }
};
