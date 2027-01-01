import java.util.*;
class Solution {
    public int[] survivingBarges(int[] barges) {
        int[] stack = new int[barges.length];
        int top = 0;
        for (int b : barges) {
            boolean alive = true;
            while (alive && b < 0 && top > 0 && stack[top - 1] > 0) {
                if (stack[top - 1] < -b) { top--; continue; }
                if (stack[top - 1] == -b) top--;
                alive = false;
            }
            if (alive) stack[top++] = b;
        }
        return Arrays.copyOf(stack, top);
    }
}
