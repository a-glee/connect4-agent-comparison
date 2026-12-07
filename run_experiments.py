import time
import csv
from itertools import combinations
from Connect4Simulator import (
    Connect4Simulator,
    RLAgent,
    getAgentMove,
    MODEL
)

ROWS = 4
COLUMNS = 4



def runGame(
    agentX, agentO,
    MCAgent,
    depth=4, model=MODEL,
    timeLimit=1.0
):
    game = Connect4Simulator(ROWS, COLUMNS)

    agents = {"X": agentX, "O": agentO}
    moveCounts = {"X": 0, "O": 0}
    invalidResponses = {"X": 0, "O": 0}
    decisionTimes = {"X": 0.0, "O": 0.0}
    nodesExplored = {"X": 0, "O": 0}
    boardEvaluations = {"X": 0, "O": 0}
    completedDepths = {"X": [], "O": []}
    moveHistory = []
    forfeited = False

    while game.winner is None:
        player = game.getCurrentPlayer()
        agent = agents[player]

        # Reset search statistics before each move
        game.resetSearchStats()

        start = time.perf_counter()

        try:
            columnNumber, retries = getAgentMove(
                game, agent, depth, model, timeLimit, MCAgent=MCAgent
            )

        
        except ValueError:
            if agent != "llm":
                raise

            decisionTimes[player] += time.perf_counter() - start
            invalidResponses[player] += 3
            game.winner = "O" if player == "X" else "X"
            forfeited = True
            break

        # Record statistics for the current move
        decisionTimes[player] += time.perf_counter() - start
        invalidResponses[player] += retries
        nodesExplored[player] += game.nodesExplored
        boardEvaluations[player] += game.boardEvaluations

        # Record completed search depth for iterative deepening
        if agent == "iddfs":
            completedDepths[player].append(game.completedDepth)

        if not game.makeMove(columnNumber):
            raise RuntimeError(f"{agent} returned an invalid move.")

        moveCounts[player] += 1
        moveHistory.append(columnNumber)

    winner = (
        "Draw" if game.winner == "Draw"
        else agents[game.winner]
    )

    return {
        "agentX": agentX,
        "agentO": agentO,
        "winner": winner,
        "winningPlayer": game.winner,
        "depth": depth,
        "timeLimit": timeLimit,
        "model": model,
        "movesX": moveCounts["X"],
        "movesO": moveCounts["O"],
        "invalidResponsesX": invalidResponses["X"],
        "invalidResponsesO": invalidResponses["O"],
        "decisionTimeX": decisionTimes["X"],
        "decisionTimeO": decisionTimes["O"],
        "nodesExploredX": nodesExplored["X"],
        "nodesExploredO": nodesExplored["O"],
        "boardEvaluationsX": boardEvaluations["X"],
        "boardEvaluationsO": boardEvaluations["O"],
        "averageDepthX": (
            sum(completedDepths["X"]) / len(completedDepths["X"])
            if completedDepths["X"] else None
        ),
        "averageDepthO": (
            sum(completedDepths["O"]) / len(completedDepths["O"])
            if completedDepths["O"] else None
        ),
        "maxDepthX": max(completedDepths["X"], default=None),
        "maxDepthO": max(completedDepths["O"], default=None),
        "moveHistory": " ".join(str(move) for move in moveHistory),
        "forfeit": forfeited
    }


def runTournament(
    MCAgent,
    agents,
    gamesPerPair=10,
    depth=4,
    model=MODEL,
    timeLimit=1.0,
    filename="results.csv"
):
    if gamesPerPair <= 0 or gamesPerPair % 2 != 0:
        raise ValueError("gamesPerPair must be positive and even.")

    results = []

    for agent1, agent2 in combinations(agents, 2):
        print(f"\nMatchup: {agent1} vs. {agent2}")

        for i in range(gamesPerPair):

            # Alternate which agent goes first
            if i % 2 == 0:
                agentX, agentO = agent1, agent2
            else:
                agentX, agentO = agent2, agent1

            result = runGame(
                agentX, agentO,
                MCAgent=MCAgent,
                depth=depth,
                model=model,
                timeLimit=timeLimit
            )

            result["gameNumber"] = i + 1
            results.append(result)

            # Save results after each completed game
            saveResults(results, filename)

            print(
                f"Game {i + 1}/{gamesPerPair}: "
                f"{agentX} (X) vs. {agentO} (O) "
                f"-> Winner: {result['winner']}"
            )

    return results


def saveResults(results, filename="results.csv"):
    if not results:
        return

    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)


def printResults(results, agents):

    for agent1, agent2 in combinations(agents, 2):
        matchup = [
            result for result in results
            if {result["agentX"], result["agentO"]}
            == {agent1, agent2}
        ]

        wins1 = sum(r["winner"] == agent1 for r in matchup)
        wins2 = sum(r["winner"] == agent2 for r in matchup)
        draws = sum(r["winner"] == "Draw" for r in matchup)

        print(f"\n{agent1} vs. {agent2}")
        print(f"  {agent1} wins: {wins1}")
        print(f"  {agent2} wins: {wins2}")
        print(f"  Draws: {draws}")
        print(f"  {agent1} win rate: {wins1 / len(matchup):.1%}")
        print(f"  {agent2} win rate: {wins2 / len(matchup):.1%}")


if __name__ == "__main__":
    agents = [
        "llm",
        "minimax",
        "expectimax",
        "alphabeta",
        "iddfs",
        "montecarlo"
    ]

    # make and train MC agent
    MC = RLAgent()
    MC.trainMC(ROWS, COLUMNS, iterations=1000) 
    MC.epsilon = 0        


    results = runTournament(
        MC,
        agents,
        gamesPerPair=10,
        depth=4,
        model=MODEL,
        timeLimit=2.0,
        filename="results.csv"
    )

    printResults(results, agents)
