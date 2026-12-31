"""Single-execution Java driver template with JSON parser and TreeNode/ListNode helpers."""

JAVA_TEMPLATE = '''\
import java.util.*;
{hoisted_imports}
class TreeNode {{
    int val;
    TreeNode left, right;
    TreeNode(int v) {{ val = v; }}
}}

class ListNode {{
    int val;
    ListNode next;
    ListNode(int v) {{ val = v; }}
    ListNode(int v, ListNode n) {{ val = v; next = n; }}
}}

{candidate_code}

public class Main {{
    static final String DELIM = "{delimiter}";
    static String s;
    static int pos;

    static void skip() {{ while (pos < s.length() && s.charAt(pos) <= ' ') pos++; }}

    static Object parseVal() {{
        skip();
        char c = s.charAt(pos);
        if (c == '[') {{
            pos++;
            List<Object> list = new ArrayList<>();
            skip();
            if (pos < s.length() && s.charAt(pos) == ']') {{ pos++; return list; }}
            while (pos < s.length()) {{
                list.add(parseVal());
                skip();
                if (pos < s.length() && s.charAt(pos) == ',') {{ pos++; continue; }}
                if (pos < s.length() && s.charAt(pos) == ']') {{ pos++; break; }}
                break;
            }}
            return list;
        }}
        if (c == '"') return parseStr();
        if (c == 'n') {{ pos += 4; return null; }}
        if (c == 't') {{ pos += 4; return Boolean.TRUE; }}
        if (c == 'f') {{ pos += 5; return Boolean.FALSE; }}
        int start = pos;
        while (pos < s.length() && "-0123456789".indexOf(s.charAt(pos)) >= 0) pos++;
        return Integer.parseInt(s.substring(start, pos));
    }}

    static String parseStr() {{
        pos++;
        StringBuilder sb = new StringBuilder();
        while (pos < s.length()) {{
            char c = s.charAt(pos++);
            if (c == '"') break;
            if (c == '\\\\' && pos < s.length()) {{
                char e = s.charAt(pos++);
                if (e == 'n') sb.append('\\n');
                else if (e == 't') sb.append('\\t');
                else if (e == 'r') sb.append('\\r');
                else if (e == 'u' && pos + 4 <= s.length()) {{
                    sb.append((char) Integer.parseInt(s.substring(pos, pos + 4), 16));
                    pos += 4;
                }} else sb.append(e);
            }} else sb.append(c);
        }}
        return sb.toString();
    }}

    static int asInt(Object o) {{ return ((Number) o).intValue(); }}
    static String asStr(Object o) {{ return (String) o; }}

    @SuppressWarnings("unchecked")
    static int[] asIntArr(Object o) {{
        List<Object> l = (List<Object>) o;
        int[] a = new int[l.size()];
        for (int i = 0; i < l.size(); i++) a[i] = asInt(l.get(i));
        return a;
    }}

    @SuppressWarnings("unchecked")
    static int[][] asInt2D(Object o) {{
        List<Object> l = (List<Object>) o;
        int[][] a = new int[l.size()][];
        for (int i = 0; i < l.size(); i++) a[i] = asIntArr(l.get(i));
        return a;
    }}

    @SuppressWarnings("unchecked")
    static TreeNode asTree(Object o) {{
        List<Object> v = (List<Object>) o;
        if (v.isEmpty() || v.get(0) == null) return null;
        TreeNode root = new TreeNode(asInt(v.get(0)));
        Queue<TreeNode> q = new ArrayDeque<>();
        q.offer(root);
        int i = 1;
        while (!q.isEmpty() && i < v.size()) {{
            TreeNode n = q.poll();
            if (i < v.size() && v.get(i) != null) {{
                n.left = new TreeNode(asInt(v.get(i))); q.offer(n.left);
            }}
            i++;
            if (i < v.size() && v.get(i) != null) {{
                n.right = new TreeNode(asInt(v.get(i))); q.offer(n.right);
            }}
            i++;
        }}
        return root;
    }}

    @SuppressWarnings("unchecked")
    static ListNode asList(Object o) {{
        List<Object> v = (List<Object>) o;
        ListNode dummy = new ListNode(0), cur = dummy;
        for (Object x : v) {{ cur.next = new ListNode(asInt(x)); cur = cur.next; }}
        return dummy.next;
    }}

    static String toJson(int v) {{ return Integer.toString(v); }}
    static String toJson(boolean v) {{ return Boolean.toString(v); }}
    static String toJson(String v) {{
        StringBuilder sb = new StringBuilder("\\"");
        for (int i = 0; i < v.length(); i++) {{
            char c = v.charAt(i);
            if (c == '"' || c == '\\\\') sb.append('\\\\').append(c);
            else if (c == '\\n') sb.append("\\\\n");
            else if (c == '\\r') sb.append("\\\\r");
            else if (c == '\\t') sb.append("\\\\t");
            else sb.append(c);
        }}
        return sb.append('"').toString();
    }}
    static String toJson(int[] a) {{
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < a.length; i++) {{ if (i > 0) sb.append(','); sb.append(a[i]); }}
        return sb.append(']').toString();
    }}
    static String toJson(double[] a) {{
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < a.length; i++) {{ if (i > 0) sb.append(','); sb.append(a[i]); }}
        return sb.append(']').toString();
    }}
    static String toJson(List<?> a) {{
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < a.size(); i++) {{ if (i > 0) sb.append(','); sb.append(a.get(i)); }}
        return sb.append(']').toString();
    }}
    static String toJson(ListNode h) {{
        StringBuilder sb = new StringBuilder("[");
        Set<ListNode> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        boolean first = true;
        while (h != null) {{
            if (!seen.add(h)) throw new IllegalStateException("Cycle detected in ListNode");
            if (!first) sb.append(',');
            first = false;
            sb.append(h.val);
            h = h.next;
        }}
        return sb.append(']').toString();
    }}
    static String toJson(TreeNode r) {{
        if (r == null) return "[]";
        List<Integer> out = new ArrayList<>();
        Queue<TreeNode> q = new LinkedList<>();
        q.offer(r);
        while (!q.isEmpty()) {{
            TreeNode n = q.poll();
            if (n == null) out.add(null);
            else {{ out.add(n.val); q.offer(n.left); q.offer(n.right); }}
        }}
        while (!out.isEmpty() && out.get(out.size() - 1) == null) out.remove(out.size() - 1);
        return toJson(out);
    }}

    @SuppressWarnings("unchecked")
    public static void main(String[] args) throws Exception {{
        Scanner sc = new Scanner(System.in);
        s = sc.useDelimiter("\\\\A").hasNext() ? sc.next() : "[]";
        pos = 0;
        List<Object> cases = (List<Object>) parseVal();
        Solution sol = new Solution();
        for (int idx = 0; idx < cases.size(); idx++) {{
            List<Object> row = (List<Object>) cases.get(idx);
            System.out.println(DELIM + ":" + idx + ":" + toJson({call_expr}));
        }}
    }}
}}
'''
