use strict;
use warnings;
use Time::HiRes qw(clock_gettime CLOCK_MONOTONIC);
sub kernel {
    my ($n,$s)=@_;
    my $checksum=0;
    for my $i (0..$n-1) {
        $s=(((($s<<5)|($s>>27))^$i)+0x9e3779b9)&0xffffffff;
        $checksum^=$s;
    }
    return $checksum;
}
sub report {
    my ($p)=@_;
    my @t=(0)x128;
    for (my $i=0;$i<length($p);$i+=11) {
        my ($a,$b,$tab,$sign)=unpack('C4',substr($p,$i,4));
        $a-=48; $b-=48;
        my $k=2*(10*$a+$b);
        die unless $a>=0 && $a<=9 && $b>=0 && $b<=9 && $k<128 &&
                    $tab==9 && substr($p,$i+10,1) eq "\n" && ($sign==43 || $sign==45);
        my $v=0;
        for my $j (4..9) {
            my $d=ord(substr($p,$i+$j,1))-48;
            die if $d<0 || $d>9;
            $v=10*$v+$d;
        }
        $t[$k]++;
        $t[$k+1]+=$sign==45 ? -$v : $v;
    }
    return @t;
}
my $loop=$ARGV[0] eq 'loop';
my $data='';
if (!$loop) {
    open my $file,'<:raw',$ARGV[1] or die;
    local $/;
    $data=<$file> // '';
}
for (1..$ARGV[-1]) {
    my $start=clock_gettime(CLOCK_MONOTONIC);
    my @value=$loop ? kernel(@ARGV[1,2]) : report($data);
    printf "%.0f %s\n", (clock_gettime(CLOCK_MONOTONIC)-$start)*1e9, join(' ',@value);
}
