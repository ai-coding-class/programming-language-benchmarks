<?php
function kernel($n,$s) {
    $checksum=0;
    for ($i=0;$i<$n;++$i) {
        $s=(((($s<<5)|($s>>27))^$i)+0x9e3779b9)&0xffffffff;
        $checksum^=$s;
    }
    return $checksum;
}
function report($p) {
    $t=array_fill(0,128,0);
    for ($i=0;$i<strlen($p);$i+=11) {
        $a=ord($p[$i])-48;
        $b=ord($p[$i+1])-48;
        $k=2*(10*$a+$b);
        $sign=$p[$i+3];
        if ($a<0 || $a>9 || $b<0 || $b>9 || $k>=128 || $p[$i+2]!="\t" ||
            $p[$i+10]!="\n" || ($sign!='+' && $sign!='-')) throw new Exception("bad row");
        $v=0;
        for ($j=4;$j<10;++$j) {
            $d=ord($p[$i+$j])-48;
            if ($d<0 || $d>9) throw new Exception("bad digit");
            $v=10*$v+$d;
        }
        $t[$k]++;
        $t[$k+1]+=$sign=='-' ? -$v : $v;
    }
    return $t;
}
$loop=$argv[1]=='loop';
if ($loop) { $n=(int)$argv[2]; $seed=(int)$argv[3]; }
else { $data=file_get_contents($argv[2]); }
for ($i=0;$i<(int)end($argv);$i++) {
    $start=hrtime(true);
    $value=$loop ? [kernel($n,$seed)] : report($data);
    echo (hrtime(true)-$start)," ",implode(" ",$value),"\n";
}
