class Solution {
    public int[] packShelf(int[] slots) {
        int[] out = new int[slots.length];
        int write = 0;
        for (int value : slots) {
            if (value != 0) out[write++] = value;
        }
        return out;
    }
}
