// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Shafaet Brady Hussain
export const goldenAngle = 360 * (1 - (Math.sqrt(5) - 1) / 2);
export const minimumPoints = 12;
export const maximumPoints = 600;

export function calculatePattern(count, angle) {
  if (!Number.isInteger(count) || count < minimumPoints || count > maximumPoints) {
    throw new RangeError('Choose a whole number of points from 12 to 600.');
  }
  if (!Number.isFinite(angle) || angle < 0 || angle > 360) {
    throw new RangeError('Choose an angle from 0° to 360°.');
  }

  const turn = (angle % 360) * Math.PI / 180;
  const points = Array.from({length: count}, (_, i) => {
    const radius = Math.sqrt(i + 0.5);
    return {x: radius * Math.cos(i * turn), y: radius * Math.sin(i * turn)};
  });
  const nearest = new Float64Array(count).fill(Infinity);
  let closestDistance = Infinity;
  let closestPair = null;

  for (let i = 0; i < count; i++) {
    for (let j = i + 1; j < count; j++) {
      const distance = Math.hypot(points[i].x - points[j].x, points[i].y - points[j].y);
      if (distance < nearest[i]) nearest[i] = distance;
      if (distance < nearest[j]) nearest[j] = distance;
      if (distance < closestDistance) {
        closestDistance = distance;
        closestPair = [i, j];
      }
    }
  }
  return {
    points, closestDistance, closestPair,
    meanNearest: nearest.reduce((sum, distance) => sum + distance, 0) / count
  };
}

export function compareCsv(count, selectedAngle, selected, reference) {
  const row = (name, angle, pattern) => [
    name, angle, count, pattern.closestDistance.toFixed(9), pattern.meanNearest.toFixed(9)
  ].join(',');
  return [
    'case,angle_degrees,points,minimum_nearest,mean_nearest',
    row('selected', selectedAngle, selected),
    row('golden_angle_reference', goldenAngle, reference),
    ''
  ].join('\n');
}
