// Same JS semantics as worker.mjs, with explicit type annotations for Bun.
import { readFileSync } from 'node:fs';
import { hrtime } from 'node:process';

function loopChecksum(steps: number, seed: number): number {
  let state = seed;
  let checksum = 0;
  for (let index = 0; index < steps; index++) {
    const rotated = (state << 5) | (state >>> 27);
    state = ((rotated ^ index) + 0x9e3779b9) >>> 0;
    checksum ^= state;
  }
  return checksum >>> 0;
}

function transactionReport(data: Uint8Array): number[][] {
  const buckets = Array.from({ length: 64 }, () => [0, 0]);
  if (data.length % 11) throw new Error('Invalid transaction fixture');

  for (let offset = 0; offset < data.length; offset += 11) {
    const tens = data[offset] - 48;
    const ones = data[offset + 1] - 48;
    const category = tens * 10 + ones;
    const sign = data[offset + 3];
    if (tens < 0 || tens > 9 || ones < 0 || ones > 9 || category >= 64 ||
        data[offset + 2] !== 9 || data[offset + 10] !== 10 || (sign !== 43 && sign !== 45)) {
      throw new Error('Invalid transaction fixture');
    }
    let cents = 0;
    for (let column = offset + 4; column < offset + 10; column++) {
      const digit = data[column] - 48;
      if (digit < 0 || digit > 9) throw new Error('Invalid amount');
      cents = cents * 10 + digit;
    }
    buckets[category][0]++;
    buckets[category][1] += sign === 45 ? -cents : cents;
  }
  return buckets;
}

function readNumber(text: string, max = 0xffffffff) {
  const value = Number(text);
  if (!/^\d+$/.test(text ?? '') || !Number.isInteger(value) || value > max) {
    throw new Error('Expected a bounded unsigned integer');
  }
  return value;
}

const [workload, ...args] = process.argv.slice(2);
let work: () => number | number[][];
if (workload === 'loop' && args.length === 3) {
  const [steps, seed] = args.map(value => readNumber(value));
  work = () => loopChecksum(steps, seed);
} else if (workload === 'report' && args.length === 2) {
  const data = readFileSync(args[0]);
  work = () => transactionReport(data);
} else {
  throw new Error('Usage: worker loop STEPS SEED SAMPLES | report TSV SAMPLES');
}
const count = readNumber(args.at(-1), 32);
if (count < 1) throw new Error('Expected at least one sample');

const samples = [];
for (let sample = 0; sample < count; sample++) {
  const start = hrtime.bigint();
  const result = work();
  const duration = Number(hrtime.bigint() - start);
  samples.push([duration, result]);
}
process.stdout.write(samples.map(value => JSON.stringify(value)).join('\n') + '\n');
