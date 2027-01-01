# A law for extending V14 codes

Shafaet Brady Hussain · Independent researcher, TalkToAi · Preprint 1.0 · 1 January 2027

[Zenodo record](https://doi.org/10.5281/zenodo.25859138) · [Academia.edu](https://www.academia.edu/185335809/A_law_for_extending_V14_codes) · [ORCID](https://orcid.org/0009-0003-3420-7544)

[Read the paper](V14-extension-law.pdf) · [Download the checks](V14-law-checks.zip) · [Offline explorer](V14-explorer.html)

For the specified V14 tags, masks and distance requirement, 29 pairs of current size and number of legal next groups determine the counts of all supersets at every size. Adding a group that leaves as many legal next groups as possible always reaches the largest size attainable from that start. A uniform random choice from the empty start reaches 44 words with probability 13,542,911 / 28,868,448.

The PDF, HTML and ZIP are distributed side by side. To try the explorer, download the HTML and open it locally in a modern browser. It works offline. Inside the checks archive the source generates the PDF and HTML as described below.

S. B. Hussain developed V14 and posed this extension problem. OpenAI Codex derived the proposed results, drafted the paper, searched the literature and wrote and ran the checks. No external peer review or claim of historical priority.

© 2027 Shafaet Brady Hussain. Article and original tables under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Software under [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0).

The original V14 definitions
and rank table are from S. B. Hussain, DOI 10.5281/zenodo.25858095.
Earlier V14 extension results are described in DOI 10.5281/zenodo.25858759.
See the companion research paper for proofs, references and attribution.

## Reproduce the checks

Extract to a writable directory. Run these commands from that directory
with Python 3.10 or newer and assertions enabled. No third-party packages
are needed for the mathematics. The fixed-root check is the longest run.
Generated tables are overwritten in that directory. Use a fresh copy to
compare with the supplied tables.

    python law.py
    python rooted.py
    python balanced.py
    python geometry.py
    python original.py

The five matching *-run.txt files are the recorded console output.
The checks are deterministic and use integers and exact fractions.
No data downloads, random searches or optimization solvers are used.

1. law.py packs positions into two six-bit halves. It constructs the graph,
   normalizes two possible starting edges, traverses their common neighborhoods,
   tests agreement of the full child-degree distributions and calculates the
   polynomials. It cross-checks state populations by edge incidences and
   verifies the two nonisomorphic link examples on the original bits.
2. rooted.py starts over from the raw 14-bit words and all inter-group distances,
   traverses every clique through one fixed vertex, and compares the results
   to states.json. It checks all two-level incidence identities. The empty
   start is handled separately. All groups are equivalent under prefix XOR.
3. balanced.py fixes one balanced group, counts actual core and maximum
   supersets by subset incidence, then checks every balanced clique through
   that root by a separate search. It compares with the formula and states.json.
   Permutations within halves act transitively on the balanced roots.
4. geometry.py uses the analytic types in the note. It checks all 29 rows,
   both sets of coefficients, the possible exceptions to sorted-degree
   dominance, and the greedy and random selection rules.
   U denotes a single parity class with a center. M denotes a normalized
   singleton and a balanced set. The suffix S is the star in the note.
   M5 and M5S give the same state, as do M6 and M6S. T marks a blocked
   state with fewer than 44 words. X marks a split with both sides at least two.
5. original.py examines every nonempty union of the eight original groups.
   The eight input representatives are ranks 0 through 7, given in decimal.
   It verifies the full 32-word example by direct distances too.

## Reading the tables

* states.csv and states.json describe all admissible sets including empty.
  Objects are word sets at fixed coordinates. No relabeling is counted.
  The column d is the number of legal additional groups, without a balance
  filter. The next field maps a child's d to its frequency.
  The JSON coefficient arrays count supersets by number of added groups,
  starting with zero. CSV coefficient columns use final word size instead.
  The current set counts once. A terminal superset admits no further addition.
* balanced.csv and balanced.json describe only fully balanced starts.
  The two opposition counts are listed in increasing order. The cores and
  maxima columns are per-start counts. The population column counts starts.
* greedy.csv gives exact success probabilities for reaching 44 under
  uniform random additions and under maximum remaining degree. At a start
  that cannot reach 44, greedy still reaches the largest attainable size.
* original.csv lists all 255 nonempty group subsets of the original table.

A listed representative stands for its orbit under XOR with
0, 0x3ffc, 0x1717 and 0x28eb. The allowed low bits are 01 and 10.
The distance threshold is six. Every word of a balanced set has weight seven.
No label, erasure or query constraints are used for extensions.

## Optional presentation files

    python build_explorer.py
    node test_explorer.cjs
    python note.py

The first command builds the local HTML explorer from explorer.tpl and the
computed tables. It has no network dependencies. The optional second
command uses only Node.js built-ins to check the calculator and handlers
in a minimal simulated DOM. It reads original.csv as a comparison.
The third command rebuilds the PDF with ReportLab and requires calibri.ttf,
calibrib.ttf, georgia.ttf and consola.ttf. It uses C:/Windows/Fonts by
default. Set the V14_FONT_DIR environment variable to specify another
folder containing those font files. Fonts are not redistributed.

One example to try in the explorer uses 3629, 7257 and 6325. It has 64 legal
next groups. Adding 2753 produces a terminal 16-word set. Adding 3525
retains 16 maximum supersets instead. Undo restores the previous start.



