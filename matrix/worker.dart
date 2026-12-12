import 'dart:io';
import 'dart:typed_data';
int loop(int n,int state) {
  int checksum=0;
  for(int i=0;i<n;i++){
    state=((((state<<5)|(state>>27))^i)+0x9e3779b9)&0xffffffff;
    checksum^=state;
  }
  return checksum;
}
List<int> report(Uint8List p){
  final t=Int64List(128);
  for(int i=0;i<p.length;i+=11){
    int a=p[i]-48,b=p[i+1]-48,k=2*(10*a+b);
    if(a<0||a>9||b<0||b>9||k>=128||p[i+2]!=9||p[i+10]!=10||
       (p[i+3]!=43&&p[i+3]!=45)) throw FormatException();
    int v=0;
    for(int j=4;j<10;j++){
      int d=p[i+j]-48;
      if(d<0||d>9) throw FormatException();
      v=10*v+d;
    }
    t[k]++;
    t[k+1]+=p[i+3]==45 ? -v : v;
  }
  return t;
}
void main(List<String> args){
  final isLoop=args[0]=='loop';
  final n=isLoop?int.parse(args[1]):0, seed=isLoop?int.parse(args[2]):0;
  final p=isLoop?Uint8List(0):File(args[1]).readAsBytesSync();
  for(int i=0;i<int.parse(args.last);i++){
    final clock=Stopwatch()..start();
    final result=isLoop?[loop(n,seed)]:report(p);
    clock.stop();
    print('${clock.elapsedTicks*1000000000~/clock.frequency} ${result.join(" ")}');
  }
}
