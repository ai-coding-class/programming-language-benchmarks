import { hrtime } from "node:process";

function sieve(n) {
  const flags = new Uint8Array(n + 1);
  for (let p = 2; p * p <= n; p++) {
    if (flags[p]) continue;
    for (let k = p * p; k <= n; k += p) flags[k] = 1;
  }
  let count = 0, sum = 0, last = 0;
  for (let k = 2; k <= n; k++) {
    if (flags[k]) continue;
    count++;
    sum += k;
    last = k;
  }
  return [count, sum, last];
}

const [limit, calls] = process.argv.slice(2).map(Number);
for (let i = 0; i < calls; i++) {
  const start = hrtime.bigint();
  const result = sieve(limit);
  const elapsed = hrtime.bigint() - start;
  console.log([elapsed, ...result].join(" "));
}
