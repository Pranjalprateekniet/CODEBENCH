#include <unordered_map>
#include <vector>
class Solution {
public:
    std::vector<int> topRequested(std::vector<int>& requests, int k) {
        std::unordered_map<int, int> counts;
        for (int r : requests) counts[r]++;
        std::vector<std::vector<int>> buckets(requests.size() + 1);
        for (auto& [value, c] : counts) buckets[c].push_back(value);
        std::vector<int> out;
        for (int c = requests.size(); c > 0 && (int)out.size() < k; --c) {
            for (int v : buckets[c]) {
                if ((int)out.size() < k) out.push_back(v);
            }
        }
        return out;
    }
};
