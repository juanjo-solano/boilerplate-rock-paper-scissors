def player(prev_play, opponent_history=[]):
    moves = ("R", "P", "S")
    beats = {"R": "P", "P": "S", "S": "R"}

    if not prev_play:
        player.state = {
            "opponent": [],
            "ours": [],
            "predictions": {},
            "correct": {},
        }

    state = player.state
    if prev_play:
        for name, prediction in state["predictions"].items():
            state["correct"][name] += prediction == prev_play
        state["opponent"].append(prev_play)
        opponent_history.append(prev_play)

    opponent = state["opponent"]
    ours = state["ours"]
    predictions = {}

    if ours:
        predictions["kris"] = beats[ours[-1]]

        # Mrugesh counters the most common move from our recent history.
        recent_ours = ([""] + ours)[-10:]
        most_frequent = max(set(recent_ours), key=recent_ours.count)
        if most_frequent == "":
            most_frequent = "S"
        predictions["mrugesh"] = beats[most_frequent]

        # Abbey predicts which move we tend to make after our last move.
        abbey_history = ["R"] + ours
        transitions = {}
        for first, following in zip(abbey_history, abbey_history[1:]):
            key = first + following
            transitions[key] = transitions.get(key, 0) + 1
        last_ours = abbey_history[-1]
        following = max(
            moves,
            key=lambda move: transitions.get(last_ours + move, 0),
        )
        predictions["abbey"] = beats[following]

    # Detect repeating sequences, including Quincy's five-move cycle.
    for period in range(1, len(opponent) // 2 + 1):
        if all(opponent[index] == opponent[index - period]
               for index in range(period, len(opponent))):
            predictions["cycle"] = opponent[-period]
            break

    # Predict from the longest previously observed suffix.
    for context_length in range(min(5, len(opponent)), 0, -1):
        context = opponent[-context_length:]
        continuations = [
            opponent[index + context_length]
            for index in range(len(opponent) - context_length)
            if opponent[index:index + context_length] == context
        ]
        if continuations:
            predictions["context"] = max(
                moves, key=lambda move: continuations.count(move)
            )
            break

    state["predictions"] = predictions
    state["correct"].setdefault("kris", 0)
    state["correct"].setdefault("mrugesh", 0)
    state["correct"].setdefault("abbey", 0)
    state["correct"].setdefault("cycle", 0)
    state["correct"].setdefault("context", 0)

    if predictions:
        # Favor predictors with a proven track record; ties use a stable order.
        priority = ("kris", "mrugesh", "abbey", "cycle", "context")
        best = max(
            predictions,
            key=lambda name: (state["correct"][name], -priority.index(name)),
        )
        guess = predictions[best]
    else:
        guess = "R"

    play = beats[guess]
    state["ours"].append(play)
    return play
