from psynet.trial.static import StaticNode

COLORS = ["yellow", "orange", "green", "blue", "purple", "pink", "red", "brown", "grey" ]

def get_nodes():
    #domains = ["communication", "music"]
    domains = ["communication"]
    grid_sizes = [8]
    drum_kits = ["snare+kick", "hihat+snare+kick"]
    blocks = [(d, g, k) for d in domains for g in grid_sizes for k in drum_kits]

    nodes = [
        StaticNode(
            definition={"color": color,
                        "domain": d,
                        "grid_size": g,
                        "drum_kit": k,
                        "repetition": repetition},
            block=f"{d}_{g}_{k}"
        )
        for color in COLORS
        for repetition in ["1"]  # tbd, ["1", "2", "3"]
        for (d, g, k) in blocks
    ]
    return nodes
