# connect4-agent-comparison

Group members: Yichen Liu, Emily Lan, Jing Russell, Annabelle Lee

This project implements a Connect4 game, running multiple agents (llm model gpt-6.2-sol, minimax, expectimax, minimax with alpha-beta pruning, iterative deepening, and monte carlo) against one another round robin style.

# Requirements 
Requires openai and API key for the LLM agent

```bash
pip install openai
export OPENAI_API_KEY=<your-key>
```

# Usage
Run this script and pass Connect4 board dimensions. Minimum size board is 4x4.

```bash
python run_experiments.py <rows> <cols>
```

The script generates "results_{row}x{cols}.csv" to document outcomes of each of the agent matchups 