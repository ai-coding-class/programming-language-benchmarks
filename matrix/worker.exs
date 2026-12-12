defmodule Bench do
  import Bitwise
  def loop(n,s), do: [step(0,n,s,0)]
  defp step(n,n,_s,checksum), do: checksum
  defp step(i,n,s,checksum) do
    v = (bxor((s <<< 5) ||| (s >>> 27), i) + 0x9e3779b9) &&& 0xffffffff
    step(i+1,n,v,bxor(checksum,v))
  end
  def report(p), do: scan(p,Tuple.duplicate(0,128))
  defp scan(<<>>,t), do: Tuple.to_list(t)
  defp scan(<<a,b,9,s,digits::binary-size(6),10,rest::binary>>,t)
       when a in 48..57 and b in 48..57 and s in [43,45] do
    k = 2*((a-48)*10+b-48)
    v = amount(digits,0)
    cents = elem(t,k+1) + if(s==45, do: -v, else: v)
    scan(rest, t |> put_elem(k,elem(t,k)+1) |> put_elem(k+1,cents))
  end
  defp amount(<<>>,v), do: v
  defp amount(<<d,rest::binary>>,v) when d in 48..57, do: amount(rest,v*10+d-48)
end
args = System.argv()
work = case args do
  ["loop",n,seed,_] ->
    count = String.to_integer(n)
    state = String.to_integer(seed)
    fn -> Bench.loop(count,state) end
  ["report",path,_] ->
    p = File.read!(path)
    fn -> Bench.report(p) end
end
for _ <- 1..String.to_integer(List.last(args)) do
  start = System.monotonic_time(:nanosecond)
  value = work.()
  elapsed = System.monotonic_time(:nanosecond)-start
  IO.puts(Enum.join([elapsed|value]," "))
end
