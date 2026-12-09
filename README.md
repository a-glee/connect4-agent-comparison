# connect4-agent-comparison

Group members: Emily Lan, Annabelle Lee, Yichen Liu, Jing Russell

This project implements a Connect4 game, running multiple agents (LLM model gpt-6.2-sol, minimax, expectimax, minimax with alpha-beta pruning, iterative deepening, and monte carlo) against one another round robin style.

# Requirements 
Requires:
-python

for LLM agent:
-openai and API key 

for visuals:
-pandas
-matplotlib
-seaborn

```bash
pip install openai pandas matplotlib seaborn
export OPENAI_API_KEY=<your-key>
```

# Usage
Run this script and pass Connect4 board dimensions. Minimum size board is 4x4.

Run the full round-robin comparison:

Example: 
python run_experiments.py 6 7

```bash
python run_experiments.py <rows> <cols>
```

The script generates "results_{rows}x{cols}.csv" to document outcomes of each of the agent matchups 

To play/run a single game:

examples: 
python Connect4Simulator.py 6 7 human alphabeta
python Connect4Simulator.py 7 7 minimax expectimax 5

```bash
python Connect4Simulator.py <rows> <cols> <agentX> <agentO> [depth] [model]
```

To plot wins heatmap and time dotplot of tournament from a csv file: 

example:
python visuals.py results_4x4.csv
```bash
python visuals.py csv_file.csv
```