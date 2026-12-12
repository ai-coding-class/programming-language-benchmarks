def sieve(n)
  flags = "\0".b * (n + 1)
  p = 2
  while p * p <= n
    if flags.getbyte(p).zero?
      k = p * p
      while k <= n
        flags.setbyte(k, 1)
        k += p
      end
    end
    p += 1
  end
  count = total = last = 0
  2.upto(n) do |k|
    next unless flags.getbyte(k).zero?
    count += 1
    total += k
    last = k
  end
  [count, total, last]
end

limit, calls = ARGV.map(&:to_i)
calls.times do
  start = Process.clock_gettime(Process::CLOCK_MONOTONIC, :nanosecond)
  result = sieve(limit)
  elapsed = Process.clock_gettime(Process::CLOCK_MONOTONIC, :nanosecond) - start
  puts ([elapsed] + result).join(" ")
end
