import matplotlib.pyplot as plt
import sys
import pandas as pd
from pathlib import Path
import seaborn as sns

# HEATMAP
def generateHeatMap(df):
    """
    takes in a dataframe and generates a heatmap based on agents and 
    opponents' total scores.
    each agent receives 1 point for wins and 0.5 for draws. Scores are
    the total points / total games the agent played. 
    """
    agents = set(df["agentX"])

    # dict in dict to store wins and games
    wins = {a: dict.fromkeys(agents, 0) for a in agents}
    games = {a: dict.fromkeys(agents, 0) for a in agents}

    # go through each row and add to wins/games
    for _, row in df.iterrows():
        a1, a2, w = row["agentX"], row["agentO"], row["winner"]

        games[a1][a2] += 1
        games[a2][a1] += 1

        if w == a1: 
            wins[a1][a2] += 1
        elif w == a2:
            wins[a2][a1] += 1
        # if we want to give equal credit to draws, if not comment out
        else:
            wins[a1][a2] += 0.5
            wins[a2][a1] += 0.5

    wins_df = pd.DataFrame(wins).T
    games_df = pd.DataFrame(games).T
    win_rate = wins_df / games_df

    sorted_agents = win_rate.mean(axis=1).sort_values(ascending=False).index
    sorted_rate = win_rate.loc[sorted_agents, sorted_agents]

    plt.figure(figsize=(10, 6))
    sns.heatmap(sorted_rate, annot=True, fmt=".0%", cmap="RdYlGn", vmin=0, vmax=1)

    plt.xlabel("Opponent")
    plt.ylabel("Agent")
    # plt.title("Sorted Agent Matchup Win Rate") # if js win rate, ignoring draws
    plt.title("Sorted Agent Matchup Score (Win = 1, Draw = 0.5)")
    plt.show()


# CATEGORICAL DOT PLOT: x axis agent, y is:
#   1) decision time with colors for each opponent
#   2) nodes expanded with colors for each opponent
def generateDotPlot(df, metric, extraUnitLabels="", exclude=[]):
    """
    generates a dot plot comparing a given metric across different agents.
    params: 
        df=dataframe
        metric=linear metric to plot
        extraUnitLabels=anything to add to metric label
        exlude=list of agents to exclude from graphing
    """

    plt.figure(figsize=(10,6))

    df_filtered = df[~df["agentX"].isin(exclude) & ~df["agentO"].isin(exclude)].copy()

    # plot with x=agents, y=prob nodes and decision time (but whatever's passed in)
    # color based on oopponent
    sns.stripplot(
        data=df_filtered,
        x="agentX",
        y=metric, 
        hue="agentO",
        size=8,
        jitter=True,
        palette="tab10",
        legend=True
    )

    if (df[metric] <= 0).any():
        plt.yscale("symlog", linthresh=1) # symlog shows 0
    else:
        plt.yscale("log")

    plt.title(f"{metric} For Each Agent")
    plt.xlabel("Agent")
    plt.ylabel(f"{metric} {extraUnitLabels}")

    plt.legend(title="Opponent", bbox_to_anchor=(1.02,1), loc="upper left")
    plt.tight_layout()
    plt.show()

def isValidCSV():
    # make sure is found, readable, directory
    try:
        file = sys.argv[1]
        path = Path(file)
        if path.is_dir():
            raise IsADirectoryError(f"'{path} is a folder not file")
        with path.open("r", encoding="utf=8") as f: pass
    except FileNotFoundError:
        print(f"Error: file could not be found")
        sys.exit(1)
    except IndexError:
        print("Error: use filename as argument: python visuals.py <'"'results_file.csv'"'>")
        sys.exit(1) 
    except IsADirectoryError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except PermissionError:
        print(f"Error: Permission denied trying to read file")
        sys.exit(1)
    return file

if __name__ == "__main__":

    file = isValidCSV()
    df = pd.read_csv(file)
    
    generateHeatMap(df)
    generateDotPlot(df, "decisionTimeX", "(s)")

    # nodesExplored seem to show much other than iddfs being a lot more, prob better to write in report
    # took out mc and llm for nodesExplored since 0
    # but maybe better way to visualize nodesExplored?

    # exclude = ["montecarlo", "llm"] 
    # generateDotPlot(df, "nodesExploredX", "", exclude)



