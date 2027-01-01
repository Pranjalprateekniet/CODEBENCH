"""Single-execution C++ driver template with JSON parser and TreeNode/ListNode helpers."""

CPP_TEMPLATE = '''\
#include <algorithm>
#include <iomanip>
#include <iostream>
#include <queue>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>
{hoisted_includes}
struct TreeNode {{
    int val;
    TreeNode *left = nullptr;
    TreeNode *right = nullptr;
    explicit TreeNode(int v) : val(v) {{}}
}};

struct ListNode {{
    int val;
    ListNode *next = nullptr;
    explicit ListNode(int v) : val(v) {{}}
    ListNode(int v, ListNode *n) : val(v), next(n) {{}}
}};

{candidate_code}

struct JVal {{
    enum Kind {{ J_NULL, J_BOOL, J_INT, J_STR, J_ARR }} kind = J_NULL;
    int num = 0;
    bool b = false;
    std::string str;
    std::vector<JVal> arr;
}};

static void skipWs(const std::string& s, size_t& p) {{
    while (p < s.size() && static_cast<unsigned char>(s[p]) <= ' ') p++;
}}

static std::string parseJStr(const std::string& s, size_t& p) {{
    p++;
    std::string out;
    while (p < s.size()) {{
        char c = s[p++];
        if (c == '"') break;
        if (c == '\\\\' && p < s.size()) {{
            char e = s[p++];
            if (e == 'n') out.push_back('\\n');
            else if (e == 't') out.push_back('\\t');
            else if (e == 'r') out.push_back('\\r');
            else out.push_back(e);
        }} else out.push_back(c);
    }}
    return out;
}}

static JVal parseJson(const std::string& s, size_t& p) {{
    skipWs(s, p);
    JVal v;
    if (p >= s.size()) return v;
    char c = s[p];
    if (c == '[') {{
        v.kind = JVal::J_ARR;
        p++;
        skipWs(s, p);
        if (p < s.size() && s[p] == ']') {{ p++; return v; }}
        while (p < s.size()) {{
            v.arr.push_back(parseJson(s, p));
            skipWs(s, p);
            if (p < s.size() && s[p] == ',') {{ p++; continue; }}
            if (p < s.size() && s[p] == ']') {{ p++; break; }}
            break;
        }}
        return v;
    }}
    if (c == '"') {{ v.kind = JVal::J_STR; v.str = parseJStr(s, p); return v; }}
    if (c == 'n') {{ p += 4; return v; }}
    if (c == 't') {{ v.kind = JVal::J_BOOL; v.b = true; p += 4; return v; }}
    if (c == 'f') {{ v.kind = JVal::J_BOOL; v.b = false; p += 5; return v; }}
    v.kind = JVal::J_INT;
    size_t start = p;
    while (p < s.size() && (s[p] == '-' || (s[p] >= '0' && s[p] <= '9'))) p++;
    v.num = std::stoi(s.substr(start, p - start));
    return v;
}}

static int asInt(const JVal& v) {{ return v.num; }}
static std::string asStr(const JVal& v) {{ return v.str; }}
static std::vector<int> asIntVec(const JVal& v) {{
    std::vector<int> out;
    out.reserve(v.arr.size());
    for (const auto& x : v.arr) out.push_back(x.num);
    return out;
}}
static std::vector<std::vector<int>> asInt2D(const JVal& v) {{
    std::vector<std::vector<int>> out;
    out.reserve(v.arr.size());
    for (const auto& x : v.arr) out.push_back(asIntVec(x));
    return out;
}}
static TreeNode* asTree(const JVal& v) {{
    if (v.arr.empty() || v.arr[0].kind == JVal::J_NULL) return nullptr;
    TreeNode* root = new TreeNode(v.arr[0].num);
    std::queue<TreeNode*> q;
    q.push(root);
    size_t i = 1;
    while (!q.empty() && i < v.arr.size()) {{
        TreeNode* n = q.front(); q.pop();
        if (i < v.arr.size() && v.arr[i].kind != JVal::J_NULL) {{
            n->left = new TreeNode(v.arr[i].num);
            q.push(n->left);
        }}
        i++;
        if (i < v.arr.size() && v.arr[i].kind != JVal::J_NULL) {{
            n->right = new TreeNode(v.arr[i].num);
            q.push(n->right);
        }}
        i++;
    }}
    return root;
}}
static ListNode* asList(const JVal& v) {{
    ListNode dummy(0);
    ListNode* cur = &dummy;
    for (const auto& x : v.arr) {{ cur->next = new ListNode(x.num); cur = cur->next; }}
    return dummy.next;
}}

static std::string toJson(int v) {{ return std::to_string(v); }}
static std::string toJson(bool v) {{ return v ? "true" : "false"; }}
static std::string toJson(const std::string& v) {{
    std::string out = "\\"";
    for (char c : v) {{
        if (c == '"' || c == '\\\\') {{ out.push_back('\\\\'); out.push_back(c); }}
        else if (c == '\\n') out += "\\\\n";
        else if (c == '\\r') out += "\\\\r";
        else if (c == '\\t') out += "\\\\t";
        else out.push_back(c);
    }}
    return out + "\\"";
}}
static std::string toJson(const std::vector<int>& a) {{
    std::ostringstream os; os << '[';
    for (size_t i = 0; i < a.size(); ++i) {{ if (i) os << ','; os << a[i]; }}
    os << ']'; return os.str();
}}
static std::string toJson(const std::vector<double>& a) {{
    std::ostringstream os; os << std::setprecision(17) << '[';
    for (size_t i = 0; i < a.size(); ++i) {{ if (i) os << ','; os << a[i]; }}
    os << ']'; return os.str();
}}
static std::string toJson(ListNode* h) {{
    std::ostringstream os; os << '[';
    std::unordered_set<ListNode*> seen;
    bool first = true;
    while (h != nullptr) {{
        if (!seen.insert(h).second) throw std::runtime_error("Cycle detected in ListNode");
        if (!first) os << ',';
        first = false; os << h->val; h = h->next;
    }}
    os << ']'; return os.str();
}}

int main() {{
    std::ostringstream buf;
    buf << std::cin.rdbuf();
    std::string raw = buf.str();
    size_t p = 0;
    JVal cases = parseJson(raw, p);
    Solution sol;
    for (size_t idx = 0; idx < cases.arr.size(); ++idx) {{
        const auto& row = cases.arr[idx].arr;
        {arg_bindings}
        std::cout << "{delimiter}:" << idx << ":"
                  << toJson(sol.{method_name}({arg_names})) << "\\n";
    }}
    return 0;
}}
'''
