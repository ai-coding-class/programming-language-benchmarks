def kernel(n,s)
  checksum=0
  n.times do |i|
    s=((((s<<5)|(s>>27))^i)+0x9e3779b9)&0xffffffff
    checksum ^= s
  end
  checksum
end
def report(p)
  t=Array.new(128,0)
  (0...p.bytesize).step(11) do |i|
    a,b=p.getbyte(i)-48,p.getbyte(i+1)-48
    k=2*(10*a+b)
    sign=p.getbyte(i+3)
    raise unless a.between?(0,9) && b.between?(0,9) && k<128 &&
      p.getbyte(i+2)==9 && p.getbyte(i+10)==10 && (sign==43 || sign==45)
    v=0
    (4..9).each do |j|
      d=p.getbyte(i+j)-48
      raise unless d.between?(0,9)
      v=v*10+d
    end
    t[k]+=1
    t[k+1]+=sign==45 ? -v : v
  end
  t
end
is_loop=ARGV[0]=='loop'
if is_loop
  n,s=ARGV[1].to_i,ARGV[2].to_i
else
  p=File.binread(ARGV[1])
end
ARGV.last.to_i.times do
  start=Process.clock_gettime(Process::CLOCK_MONOTONIC,:nanosecond)
  result=is_loop ? [kernel(n,s)] : report(p)
  elapsed=Process.clock_gettime(Process::CLOCK_MONOTONIC,:nanosecond)-start
  puts ([elapsed]+result).join(" ")
end
