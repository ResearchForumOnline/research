import test from 'node:test';
import assert from 'node:assert/strict';
import { calculatePattern, compareCsv, goldenAngle } from './model.mjs';

const published = [
  [90, '0.142315', '0.257362'],
  [140, '0.652253', '0.959648'],
  [goldenAngle, '1.546034', '1.687776']
];

test('JavaScript reproduces the three 200-point values in the Python paper', () => {
  for (const [angle, minimum, mean] of published) {
    const result = calculatePattern(200, angle);
    assert.equal(result.closestDistance.toFixed(6), minimum);
    assert.equal(result.meanNearest.toFixed(6), mean);
    assert.equal(result.points.length, 200);
  }
});

test('a full turn coincides with zero and the highlighted pair matches the minimum', () => {
  const result = calculatePattern(75, 360);
  assert.deepEqual(result, calculatePattern(75, 0));
  const [p, q] = result.closestPair.map(i => result.points[i]);
  assert.equal(Math.hypot(p.x - q.x, p.y - q.y), result.closestDistance);
});

test('input validation rejects nonfinite, fractional and out of range values', () => {
  for (const args of [[11, 90], [601, 90], [200.5, 90], [200, NaN], [200, -1], [200, 361]]) {
    assert.throws(() => calculatePattern(...args), RangeError);
  }
});

test('CSV identifies the reference and uses the same point count and metrics', () => {
  const result = compareCsv(200, 140, calculatePattern(200, 140), calculatePattern(200, goldenAngle)).trimEnd().split('\n');
  assert.equal(result.length, 3);
  assert.match(result[1], /^selected,140,200,0\.652253/);
  assert.match(result[2], /^golden_angle_reference,137\.507764.*,200,1\.546034/);
});
