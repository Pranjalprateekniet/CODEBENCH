class Solution {
    public boolean canReachEnd(int[] pads) {
        int reach = 0;
        for (int i = 0; i < pads.length; i++) {
            if (i > reach) return false;
            reach = Math.max(reach, i + pads[i]);
        }
        return true;
    }
}
