class Solution {
    public int bestRental(int[] footfall) {
        int take = 0, skip = 0;
        for (int f : footfall) {
            int newTake = skip + f;
            skip = Math.max(skip, take);
            take = newTake;
        }
        return Math.max(take, skip);
    }
}
