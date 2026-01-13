import random
from psynet.trial.static import StaticNode

COLORS = ["yellow", "orange", "green", "blue", "purple", "pink", "red", "brown", "grey" ]

# Create participant groups combining grid_size and drum_kit
conditions = {
    "group_1": {"grid_size": 4, "drum_kit": "snare+kick", "domain": "communication"},
    "group_2": {"grid_size": 4, "drum_kit": "hihat+snare+kick", "domain": "communication"},
    "group_3": {"grid_size": 8, "drum_kit": "snare+kick", "domain": "communication"},
    "group_4": {"grid_size": 8, "drum_kit": "hihat+snare+kick", "domain": "communication"},
}

nodes = []
for group_name, params in conditions.items():
    for repetition in [1, 2, 3]:
        # Create a shuffled copy of colors for this repetition
        shuffled_colors = COLORS.copy()
        random.shuffle(shuffled_colors)

        for i, color in enumerate(shuffled_colors, 1):
            nodes.append(
                StaticNode(
                    definition={
                        "color": color,
                        "position": i,
                        "repetition": repetition,
                        **params
                    },
                    participant_group=group_name,
                    block=f"rep_{repetition}"
                )
            )

#for node in nodes:
#   print(f"{node.definition}")