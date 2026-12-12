public final class Sieve {
    static long[] sieve(int n) {
        byte[] flags = new byte[n + 1];
        for (int p = 2; p * p <= n; p++) {
            if (flags[p] != 0) continue;
            for (int k = p * p; k <= n; k += p) flags[k] = 1;
        }
        long count = 0, sum = 0, last = 0;
        for (int k = 2; k <= n; k++) {
            if (flags[k] != 0) continue;
            count++;
            sum += k;
            last = k;
        }
        return new long[]{count, sum, last};
    }

    public static void main(String[] args) {
        int n = Integer.parseInt(args[0]), calls = Integer.parseInt(args[1]);
        for (int i = 0; i < calls; i++) {
            long start = System.nanoTime();
            long[] answer = sieve(n);
            long ns = System.nanoTime() - start;
            System.out.println(ns + " " + answer[0] + " " + answer[1] + " " + answer[2]);
        }
    }
}
