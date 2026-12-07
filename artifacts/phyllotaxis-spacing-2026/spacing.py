#!/usr/bin/env python3
"""Synthetic radial point spacing; no real plant measurements.

SPDX-License-Identifier: MIT
Copyright (c) 2026 Shafaet Brady Hussain
"""
import csv
import math
import statistics
import sys


def points(n, angle_degrees):
    if n < 2:
        raise ValueError('at least two points are required')
    a = math.radians(angle_degrees)
    return [(math.sqrt(i + 0.5) * math.cos(i * a),
             math.sqrt(i + 0.5) * math.sin(i * a)) for i in range(n)]


def distances(coords):
    if len(coords) < 2:
        raise ValueError('at least two points are required')
    return [min(math.dist(p, q) for j, q in enumerate(coords) if j != i)
            for i, p in enumerate(coords)]


def main():
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['case', 'angle_degrees', 'points', 'minimum_nearest', 'mean_nearest'])
    golden = 360 * (1 - (math.sqrt(5) - 1) / 2)
    for label, angle in [('quarter_turn', 90.0), ('golden_angle', golden), ('fixed_140', 140.0)]:
        ds = distances(points(200, angle))
        writer.writerow([label, f'{angle:.9f}', 200, f'{min(ds):.6f}', f'{statistics.mean(ds):.6f}'])


if __name__ == '__main__':
    main()
