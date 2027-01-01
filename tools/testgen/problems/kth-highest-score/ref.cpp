#include <functional>
#include <queue>
#include <vector>
class Solution {
public:
    int kthHighest(std::vector<int>& scores, int k) {
        std::priority_queue<int, std::vector<int>, std::greater<int>> heap;
        for (int s : scores) {
            heap.push(s);
            if ((int)heap.size() > k) heap.pop();
        }
        return heap.top();
    }
};
