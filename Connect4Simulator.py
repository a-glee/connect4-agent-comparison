import sys
import re
import time
import random
from openai import OpenAI

MODEL = "gpt-6.2-sol"
client = None

class Connect4Simulator:
    #create game from rows and columns: Runtime O(nm) where n = rows and m = columns 
    def __init__(self, rows, columns):
        #set rows of game
        self.rows = rows
        #set columns of game 
        self.columns = columns
        #set current player of game 
        self.currentPlayer = "X"
        #set winner of game 
        self.winner = None
        #initalize empty board of game 
        self.board = [] 
        self.nodesExplored = 0
        self.boardEvaluations = 0
        self.completedDepth = 0
        #loop through rows of board 
        for rowIndex in range(rows):
            #update each row with a columns of board 
            self.board.append(["."] * columns)

    # Reset search statistics before each agent's move
    def resetSearchStats(self):
        self.nodesExplored = 0
        self.boardEvaluations = 0
        self.completedDepth = 0

    #print current board: Runtime O(nm) where n = rows and m = columns 
    def printBoard(self):
        #loop through each row of board 
        for row in self.board:
            #loop through each cell in row 
            for cell in row:
                #print cell
                print(cell, end=" ")
            #move to next line 
            print()
        #loop through each column of board 
        for columnIndex in range(self.columns):
            #set column number (players perspective)
            columnNumber = self.programToPlayer(columnIndex)
            #print column number (players perspective)
            print(columnNumber, end=" ")
        #move to next line
        print()

    #update board to reflect move at column number and switch current player: Runtime O(n) where n = rows
    def makeMove (self, columnNumber):
        #convert columnNumber (player perspective) to columnIndex (program perspective) 
        columnIndex = self.playerToProgram(columnNumber)
        #check if columnIndex is valid 
        if columnIndex < 0 or columnIndex >= self.columns:
            #return false: no move made 
            return False
        #store rowIndex (start at the bottom row)
        rowIndex = self.rows - 1
        #move up until reach an empty cell 
        while rowIndex >= 0 and self.board[rowIndex][columnIndex] != ".":
            #update rowIndex (move up)
            rowIndex = rowIndex - 1
        #check if empty cell is valid 
        if rowIndex < 0:
            #return false: no move made 
            return False
        #place the current player's piece in the empty cell
        self.board[rowIndex][columnIndex] = self.currentPlayer
        #check if the placed piece completes four in a row
        if self.checkWin(rowIndex, columnIndex):
            #set winner to the current player
            self.winner = self.currentPlayer
        #otherwise check if the board is full
        elif self.isFull():
            #set winner to draw
            self.winner = "Draw"
        #otherwise the game continues
        else:
            #switch current player
            self.switchCurrentPlayer()
        #return true: current player has placed piece at (rowIndex, columnIndex)
        return True
    #check if the board is full (no empty cells in the top row): Runtime O(m) where m = columns
    def isFull(self):
        #loop through each column of the top row
        for columnIndex in range(self.columns):
            #check if the cell is empty
            if self.board[0][columnIndex] == ".":
                #return false: board still has room
                return False
        #return true: every column is full
        return True
    #check if the piece at (rowIndex, columnIndex) completes four in a row: Runtime O(max(n, m)) where n = rows and m = columns
    def checkWin(self, rowIndex, columnIndex):
        #get the player who owns the piece
        player = self.board[rowIndex][columnIndex]
        #directions to check: horizontal, vertical, diagonal down-right, diagonal up-right
        directions = [(0, 1), (1, 0), (1, 1), (-1, 1)]
        #loop through each direction
        for rowStep, columnStep in directions:
            #count the placed piece itself
            count = 1
            #count in the positive direction, then the negative direction
            for sign in (1, -1):
                #start at the neighbor cell
                r = rowIndex + rowStep * sign
                c = columnIndex + columnStep * sign
                #keep going while in bounds and the cell matches the player
                while self.inBounds(r, c) and self.board[r][c] == player:
                    #update count
                    count = count + 1
                    #move to next cell in the same direction
                    r = r + rowStep * sign
                    c = c + columnStep * sign
            #check if four or more in a row
            if count >= 4:
                #return true: player has won
                return True
        #return false: no win in any direction
        return False
    #check if player has four in a row anywhere on the board: Runtime O(nm)
    def checkWinFullScan(self, player):
        #loop through each cell
        for r in range(self.rows):
            for c in range(self.columns):
                #loop through each direction (only forward, so no double counting)
                for rowStep, columnStep in [(0, 1), (1, 0), (1, 1), (-1, 1)]:
                    #check if the next four cells in this direction all belong to player
                    if all(self.inBounds(r + rowStep * k, c + columnStep * k)
                           and self.board[r + rowStep * k][c + columnStep * k] == player
                           for k in range(4)):
                        #return true: player has won
                        return True
        #return false: no win found
        return False
    #check if (rowIndex, columnIndex) is inside the board: Runtime O(1)
    def inBounds(self, rowIndex, columnIndex):
        #check if rowIndex is above the top row or below the bottom row
        if rowIndex < 0 or rowIndex >= self.rows:
            #return false: row is outside the board
            return False
        #check if columnIndex is left of the first column or right of the last column
        if columnIndex < 0 or columnIndex >= self.columns:
            #return false: column is outside the board
            return False
        #return true: both row and column are inside the board
        return True
    #helper methods
    #get current player of state: Runtime O(1)
    def getCurrentPlayer(self):
        #return current player of board 
        return self.currentPlayer
    #switch current player to the other player: Runtime O(1)
    def switchCurrentPlayer(self):
        #check if X is current player of board 
        if self.currentPlayer == "X":
            #update current player to O of board 
            self.currentPlayer = "O"
        #otherwise 
        else:
            #update current player to X of board 
            self.currentPlayer = "X"
    #return converted player number to program number 
    def playerToProgram (self, playerNumber):
        #return program number 
        return playerNumber - 1
    #return converted program number to player number 
    def programToPlayer (self, programNumber):
        #return player number 
        return programNumber + 1

    #undo the most recently placed piece in a column
    def undoMove(self, columnNumber):
        columnIndex = self.playerToProgram(columnNumber)

        if columnIndex < 0 or columnIndex >= self.columns:
            return False

        for rowIndex in range(self.rows):
            if self.board[rowIndex][columnIndex] != ".":
                removedPlayer = self.board[rowIndex][columnIndex]
                self.board[rowIndex][columnIndex] = "."
                self.currentPlayer = removedPlayer
                self.winner = None
                return True

        return False

    # Return all valid column numbers from the player's perspective
    # Runtime O(m), where m is the number of columns
    def validMoves(self):
        moves = []
        for columnIndex in range(self.columns):
            if self.board[0][columnIndex] == ".":
                moves.append(self.programToPlayer(columnIndex))
        return moves

    # Added methods to class in order to help w Monte Carlo runs -----------------
    def getState(self):
        return tuple(space for row in self.board for space in row)
    
    def getLegalActions(self):
        actions = []
        for i in range(self.columns): 
            if self.board[0][i] == ".":
                actions.append(i + 1)
        return actions

class RLAgent:
    """ 
    A Monte Carlo Agent implementation 
    Like HW 4's QLearningAgent, utilizes 
    similar methods like getQValue(state, action) and computeActionFromQValues(state)
    """
    
    def __init__(self, epsilon=0.05,gamma=0.9):
        """
        used epsilon and gamma default values from pacman assignment QLearningAgent
        """
        self.epsilon = epsilon
        self.gamma = gamma

        # state-action values
        self.Q = {}
        # keep track of visits 
        self.N = {}

    def getQValue(self, state, action):
        """
        Returns Q(state,action)
        if unvisited, initial value of 0
        """
        return self.Q.get((state, action), 0)


    def computeActionFromQValues(self, state, actions):
        """
        Compute the best action of available ones to take in a state
        Like above but returns action
        """

        if not actions: return None

        bestQ = max(self.getQValue(state, a) for a in actions)

        # if same Q values, break tie randomly (using random.choice())
        bestActions = [a for a in actions if self.getQValue(state, a) == bestQ]

        return random.choice(bestActions)


    def getAction(self, state, actions):
        """
        If possible, choose action influenced by epsilon values
        """
        if not actions: return None

        # random action based on epsilon probability
        if random.random() < self.epsilon: 
            return random.choice(actions)

        # else, action from computeActionFromQValues(state, actions)
        return self.computeActionFromQValues(state, actions)

    def update(self, run, reward):
        """
        Updates Q values based on Monte Carlo strategy (find average utility of trajectories)
        """

        # initially set to reward 
        U = reward
        # initialize as empty 
        trajectories = [0] * len(run)
        # tracks if visited already
        visited = set()

        # find accumulated dicounted returns, index backwards
        for i in range(len(run) -1, -1, -1):
            trajectories[i] = U 
            U *= self.gamma

        # update Q
        for(state, action), G in zip(run, trajectories):

            pair = (state, action)

            if pair not in visited: 
                visited.add(pair)
                # increment visit
                self.N[pair] = self.N.get(pair, 0) + 1
                # uses MC equation to get average
                self.Q[pair] = self.getQValue(state, action) + (G - self.getQValue(state, action)) / self.N[pair]

    def trainMC(self, rows, columns, iterations):

        for gameNum in range(iterations):
            # create new game
            game = Connect4Simulator(rows, columns)

            # build up this game's trajectory
            trajectory1 = []
            trajectory2 = []

            # can i change this - do i need to, assumes agent is X
            agentPlayer = "X"

            while game.winner is None:

                s = game.getState()
                a = game.getLegalActions()
                curPlayer = game.getCurrentPlayer()

                if curPlayer == agentPlayer: 
                    action = self.getAction(s, a)
                    trajectory1.append((s, action))

                else: 
                    # line below trains w random choice
                    # action = random.choice(a)
                    action = self.getAction(s, a)
                    trajectory2.append((s, action))

                game.makeMove(action)

            # assign rewards for boht
            for player, traj in [("X", trajectory1), ("O", trajectory2)]:
                if game.winner == player: 
                    reward = 1
                elif game.winner == "Draw":
                    reward = 0
                else:
                    reward = -1
                self.update(traj, reward)

def llmMove(game, model=MODEL, maxAttempts=3):
    """
    Prompt the LLM with the current board.
    Return a valid column number and the number of invalid responses.

    No evaluation function or search algorithm is given to the LLM.
    It must decide on a move itself.
    """
    global client

    if client is None:
        client = OpenAI()

    player = game.getCurrentPlayer()
    opponent = "O" if player == "X" else "X"

    boardString = "\n".join(
        " ".join(row) for row in game.board
    )

    columnLabels = " ".join(
        str(c) for c in range(1, game.columns + 1)
    )

    valid = game.validMoves()

    prompt = f"""
You are playing Connect 4 against another player.

You are {player}.
Your opponent is {opponent}.
Empty cells are represented by '.'.

The board has {game.rows} rows and {game.columns} columns.
Columns are numbered from 1 to {game.columns}, left to right.
The first displayed row is the top of the board.
Pieces fall to the lowest available row in a column.

Rules:
- Players alternate placing pieces.
- Four consecutive pieces horizontally, vertically,
  or diagonally wins.
- You may only select a column that is not full.

Current board:

{columnLabels}
{boardString}

Valid columns: {valid}

Choose the move you believe is best for winning.

Respond with ONLY the column number (1-{game.columns}).
Do not include any explanation.
"""

    for attempt in range(maxAttempts):
        response = client.responses.create(
            model=model,
            input=prompt
        )

        answer = response.output_text.strip()

        if re.fullmatch(r"[0-9]+", answer):
            column = int(answer)

            if column in valid:
                return column, attempt

        # Allow the LLM to retry after an invalid response
        prompt += (
            f"\nYour previous response ({answer!r}) was invalid. "
            f"Respond with exactly one valid column number from {valid}."
        )

    # Repeated invalid responses result in a forfeit
    raise ValueError(
        f"LLM failed to provide a valid move after {maxAttempts} attempts."
    )

def minimax(board, depth=None, maximizingPlayer=True):
    board.nodesExplored += 1

    if board.winner is not None:
        return evaluateBoard(board)

    if depth is not None and depth <= 0:
        return evaluateBoard(board)

    if maximizingPlayer:
        bestValue = float('-inf')

        for columnNumber in range(1, board.columns + 1):
            if board.makeMove(columnNumber):
                nextDepth = None if depth is None else depth - 1
                value = minimax(board, nextDepth, False)
                board.undoMove(columnNumber)
                bestValue = max(bestValue, value)

        return bestValue

    bestValue = float('inf')

    for columnNumber in range(1, board.columns + 1):
        if board.makeMove(columnNumber):
            nextDepth = None if depth is None else depth - 1
            value = minimax(board, nextDepth, True)
            board.undoMove(columnNumber)
            bestValue = min(bestValue, value)

    return bestValue

def expectimax(board, depth=None, rootPlayer="X"):
    board.nodesExplored += 1

    if board.winner is not None:
        return evaluateBoard(board)

    if depth is not None and depth <= 0:
        return evaluateBoard(board)

    decisionNode = board.getCurrentPlayer() == rootPlayer
    values = []

    for columnNumber in range(1, board.columns + 1):
        if board.makeMove(columnNumber):
            nextDepth = None if depth is None else depth - 1
            values.append(expectimax(board, nextDepth, rootPlayer))
            board.undoMove(columnNumber)

    if decisionNode:
        return max(values) if rootPlayer == "X" else min(values)

    return sum(values) / len(values)

def alphaBetaPruning(
    board,
    alpha=float("-inf"),
    beta=float("inf"),
    maximizingPlayer=True,
    depth=None,
    deadline=None
):
    # Check whether the time limit has been reached
    if deadline is not None and time.perf_counter() >= deadline:
        raise Exception()

    board.nodesExplored += 1

    if board.winner is not None:
        return evaluateBoard(board)

    if depth is not None and depth <= 0:
        return evaluateBoard(board)

    nextDepth = None if depth is None else depth - 1

    if maximizingPlayer:
        bestValue = float("-inf")

        for columnNumber in range(1, board.columns + 1):
            if board.makeMove(columnNumber):

                try:
                    value = alphaBetaPruning(board, alpha, beta, False, nextDepth, deadline)
                finally:
                    board.undoMove(columnNumber)

                bestValue = max(bestValue, value)
                alpha = max(alpha, bestValue)

                if beta <= alpha:
                    break

        return bestValue

    bestValue = float("inf")

    for columnNumber in range(1, board.columns + 1):
        if board.makeMove(columnNumber):

            try:
                value = alphaBetaPruning(board, alpha, beta, True, nextDepth, deadline)
            finally:
                board.undoMove(columnNumber)

            bestValue = min(bestValue, value)
            beta = min(beta, bestValue)

            if beta <= alpha:
                break

    return bestValue



def evaluateBoard(board):
    board.boardEvaluations += 1
    
    if board.winner == "X":
        return 10000
    if board.winner == "O":
        return -10000
    if board.winner == "Draw":
        return 0

    score = 0
    directions = [(0, 1), (1, 0), (1, 1), (-1, 1)]

    for rowIndex in range(board.rows):
        for columnIndex in range(board.columns):
            for rowStep, columnStep in directions:
                xCount = 0
                oCount = 0
                emptyCount = 0

                for offset in range(4):
                    r = rowIndex + rowStep * offset
                    c = columnIndex + columnStep * offset

                    if not board.inBounds(r, c):
                        xCount = -1
                        break

                    cell = board.board[r][c]

                    if cell == "X":
                        xCount += 1
                    elif cell == "O":
                        oCount += 1
                    else:
                        emptyCount += 1

                if xCount >= 0:
                    if oCount == 0:
                        score += (1, 4, 40, 400)[xCount]
                    if xCount == 0:
                        score -= (1, 4, 40, 400)[oCount]

    centerColumn = board.columns // 2

    for rowIndex in range(board.rows):
        if board.board[rowIndex][centerColumn] == "X":
            score += 3
        elif board.board[rowIndex][centerColumn] == "O":
            score -= 3

    return score

def iterativeDeepening(board, timeLimit=2.0):
    if board.winner is not None:
        return None, evaluateBoard(board)

    if timeLimit <= 0:
        raise ValueError("Time limit must be positive.")

    deadline = time.perf_counter() + timeLimit

    # Maximum possible search depth
    maxDepth = sum(row.count(".") for row in board.board)

    # Fallback in case no search iteration is completed
    bestMove = board.validMoves()[0]
    bestValue = None
    board.completedDepth = 0

    # Search at increasing depths until the time limit is reached
    for depth in range(1, maxDepth + 1):
        try:
            move, value = makeBestMove(
                board, depth, "alphabeta", deadline
            )

        except Exception:
            break

        # Only update the best move after completing an entire iteration
        bestMove = move
        bestValue = value
        board.completedDepth = depth

    return bestMove, bestValue

def makeBestMove(
    board,
    depth=None,
    algorithm="alphabeta",
    deadline=None
):
    board.nodesExplored += 1

    rootPlayer = board.getCurrentPlayer()
    maximizingRoot = rootPlayer == "X"

    bestMove = None
    bestValue = float("-inf") if maximizingRoot else float("inf")

    nextDepth = None if depth is None else depth - 1

    for columnNumber in range(1, board.columns + 1):

        if deadline is not None and time.perf_counter() >= deadline:
            raise Exception()

        if not board.makeMove(columnNumber):
            continue

        try:
            if algorithm == "minimax":
                moveValue = minimax(
                    board,
                    nextDepth,
                    not maximizingRoot
                )

            elif algorithm == "expectimax":
                moveValue = expectimax(
                    board,
                    nextDepth,
                    rootPlayer
                )

            elif algorithm == "alphabeta":
                moveValue = alphaBetaPruning(
                    board,
                    float("-inf"),
                    float("inf"),
                    not maximizingRoot,
                    nextDepth,
                    deadline
                )

            else:
                raise ValueError("Unknown algorithm: " + algorithm)

        finally:
            board.undoMove(columnNumber)

        if maximizingRoot:
            if moveValue > bestValue:
                bestValue = moveValue
                bestMove = columnNumber

        else:
            if moveValue < bestValue:
                bestValue = moveValue
                bestMove = columnNumber

    if deadline is not None and time.perf_counter() >= deadline:
        raise Exception()

    return bestMove, bestValue

#parse and check command-line arguments
def isValidArgument():
    if len(sys.argv) not in (5, 6, 7):
        print(
            "Usage: python Connect4Simulator.py "
            "<rows> <cols> <agentX> <agentO> [depth] [model]"
        )
        sys.exit(1)

    try:
        rows = int(sys.argv[1])
        columns = int(sys.argv[2])
        depth = int(sys.argv[5]) if len(sys.argv) >= 6 else 4

    except ValueError:
        print("Error: Rows, columns, and depth must be integers.")
        sys.exit(1)

    if rows < 4 or columns < 4:
        print("Error: Board must have at least 4 rows and 4 columns.")
        sys.exit(1)

    if depth < 1:
        print("Error: Depth must be positive.")
        sys.exit(1)

    agentX = sys.argv[3].lower()
    agentO = sys.argv[4].lower()

    validAgents = (
        "human",
        "llm",
        "minimax",
        "expectimax",
        "alphabeta",
        "iddfs",
        "montecarlo"
    )

    if agentX not in validAgents or agentO not in validAgents:
        print("Error: Unknown agent.")
        sys.exit(1)

    model = sys.argv[6] if len(sys.argv) == 7 else MODEL

    return rows, columns, agentX, agentO, depth, model

# agent selection function
def getAgentMove(game, agent, depth=4, model=MODEL, timeLimit=2.0, MCAgent=None):
    """
    Return the selected column and number of invalid LLM responses.
    """

    if agent == "llm":
        return llmMove(game, model)

    elif agent == "iddfs":
        move, value = iterativeDeepening(game, timeLimit)

    elif agent in ("minimax", "expectimax", "alphabeta"):
        move, value = makeBestMove(game, depth, agent)

    elif agent == "human":
        while True:
            answer = input(
                f"Player {game.getCurrentPlayer()}, "
                f"choose a column: "
            )

            try:
                move = int(answer)

                if move in game.validMoves():
                    return move, 0

            except ValueError:
                pass

            print("Error: Invalid column.")

    elif agent == "montecarlo":
        try:
            move = MCAgent.getAction(game.getState(), game.getLegalActions())
        except AttributeError as error:
            raise RuntimeError("no MC agent given") from error

    else:
        raise ValueError("Unknown agent: " + agent)

    return move, 0

if __name__ == "__main__":
    rows, columns, agentX, agentO, depth, model = isValidArgument()

    game = Connect4Simulator(rows, columns)

    # adding monte carlo agent and training it
    MCAgent = None
    # try to only train when needed
    if "montecarlo" in (agentX, agentO):
        MCAgent = RLAgent()
        MCAgent.trainMC(rows, columns, iterations=1000)
        MCAgent.epsilon = 0

    agents = {
        "X": agentX,
        "O": agentO
    }

    moveCounts = {"X": 0, "O": 0}
    invalidResponses = {"X": 0, "O": 0}
    forfeited = False

    while game.winner is None:
        game.printBoard()

        player = game.getCurrentPlayer()
        agent = agents[player]

        print(f"\nPlayer {player} ({agent}) is choosing a move.")

        try:
            columnNumber, retries = getAgentMove(
                game, agent, depth, model, MCAgent=MCAgent
            )

        except ValueError as error:
            print(error)

            invalidResponses[player] += 3
            game.winner = "O" if player == "X" else "X"
            forfeited = True
            break

        invalidResponses[player] += retries

        if not game.makeMove(columnNumber):
            raise RuntimeError(
                f"Agent {agent} returned an invalid move."
            )

        moveCounts[player] += 1

        print(f"Player {player} ({agent}) chose column {columnNumber}.")

        if agent == "llm":
            print(f"Invalid responses before valid move: {retries}")

        print()

    game.printBoard()

    if game.winner == "Draw":
        print("\nThe game is a draw.")
    else:
        print(
            f"\nPlayer {game.winner} "
            f"({agents[game.winner]}) wins!"
        )

        if forfeited:
            print("Game ended by forfeit.")

    print("\nGame statistics:")

    for player in ("X", "O"):
        print(f"\nPlayer {player} ({agents[player]}):")
        print(f"  Moves made: {moveCounts[player]}")
        print(f"  Invalid responses: {invalidResponses[player]}")