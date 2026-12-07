# Phyllotaxis Explorer

Change the turn angle and point count to compare two synthetic radial arrangements at the same scale. The golden angle is a fixed reference. The app marks a closest pair, displays minimum and mean nearest-neighbour distances, and exports both rows as CSV.

- **Try it online:** [Phyllotaxis Explorer on TalkToAI](https://talktoai.org/tools/phyllotaxis/)
- **Read the method:** [Flower Patterns Revisited](../../papers/flower-patterns-synthetic-spacing-2026.md)
- **Compare the implementation:** [Original Python reference](../phyllotaxis-spacing-2026/README.md)

## Run it locally

From this directory, run `python -m http.server 8000 --bind 127.0.0.1` and open `http://127.0.0.1:8000/`. The browser needs JavaScript. All calculations take place in the browser. No extra JavaScript packages are required.

Run `node --test model.test.mjs` to check agreement with the three published Python results at six decimal places, whole-turn invariance, valid input limits and CSV output.

The model uses idealised points and reports distances in arbitrary units. Comparisons depend on the chosen angle and point count. Use biological measurements and appropriate sampling for claims about real plants.

Shafaet Brady Hussain. Author-owned software in this directory uses the MIT terms in the [repository licence](../../LICENSE.md). AI assistance was used to implement and review this companion.
