import java.nio.file.*;
public class Worker {
    static long loop(int n, int state) {
        int checksum=0;
        for (int i=0; i<n; i++) {
            state=(Integer.rotateLeft(state,5)^i)+0x9e3779b9;
            checksum^=state;
        }
        return Integer.toUnsignedLong(checksum);
    }
    static long[] report(byte[] p) {
        long[] t=new long[128];
        for (int i=0;i<p.length;i+=11) {
            int a=p[i]-48,b=p[i+1]-48,k=2*(10*a+b);
            if (a<0 || a>9 || b<0 || b>9 || k>=128 || p[i+2]!=9 || p[i+10]!=10 ||
                (p[i+3]!=43 && p[i+3]!=45)) throw new IllegalArgumentException();
            int v=0;
            for (int j=4;j<10;j++) {
                int d=p[i+j]-48;
                if (d<0 || d>9) throw new IllegalArgumentException();
                v=v*10+d;
            }
            t[k]++;
            t[k+1]+=p[i+3]==45 ? -v : v;
        }
        return t;
    }
    public static void main(String[] args) throws Exception {
        boolean isLoop=args[0].equals("loop");
        int n=isLoop ? Integer.parseInt(args[1]) : 0;
        int seed=isLoop ? Integer.parseUnsignedInt(args[2]) : 0;
        byte[] data=isLoop ? null : Files.readAllBytes(Path.of(args[1]));
        int samples=Integer.parseInt(args[args.length-1]);
        for (int i=0;i<samples;i++) {
            long start=System.nanoTime();
            long[] result=isLoop ? new long[]{loop(n,seed)} : report(data);
            long elapsed=System.nanoTime()-start;
            StringBuilder line=new StringBuilder().append(elapsed);
            for (long v:result) line.append(' ').append(v);
            System.out.println(line);
        }
    }
}
