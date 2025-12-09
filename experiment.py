# pylint: disable=unused-import,abstract-method

import logging
import random

from markupsafe import Markup

import psynet.experiment
from psynet.modular_page import KeyboardPushButtonControl, ModularPage
from psynet.page import InfoPage
from psynet.timeline import Timeline
from psynet.trial.static import StaticNetwork, StaticNode, StaticTrial, StaticTrialMaker

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger()

COLORS=['orange', 'green', 'blue', 'purple', 'pink', 'red', 'brown', 'grey']

nodes = [
    StaticNode(
        definition={"color": color, "repetition": repetition},
    )
    for color in COLORS
    for repetition in ["1", "2", "3"]
]

class ColorTrial(StaticTrial):
    time_estimate = 3

    # todo: update this later, weighted situation
    def finalize_definition(self, definition, experiment, participant):
        definition["feedback_color"] = random.choice(COLORS)
        return definition

    def show_trial(self, experiment, participant):
        color = self.definition["color"]

        page = ModularPage(
            "color_trial",
            Markup(
                f"""
                    <p id='question'>Create a rhythm to describe this color: {color}</p>"""
            ),
            KeyboardPushButtonControl(
                choices=[
                    "Not at all <kbd>A</kbd>",
                    "A little <kbd>S</kbd>",
                    "Very much <kbd>D</kbd>",
                ],
                keys=["KeyA", "KeyS", "KeyD"],
                bot_response="Very much",
            ),
            time_estimate=self.time_estimate,
        )

        return page

    def show_feedback(self, experiment, participant):
         return InfoPage(f"Your partner chose {self.definition['feedback_color']} but you were describing {self.definition['color']}.")


class ColorTrialMaker(StaticTrialMaker):
    pass


trial_maker = ColorTrialMaker(
    id_="colors",
    trial_class=ColorTrial,
    nodes=nodes,
    expected_trials_per_participant=9,
    max_trials_per_block=9,
    allow_repeated_nodes=False,
    balance_across_nodes=False,
    check_performance_at_end=False,
    check_performance_every_trial=False,
    target_n_participants=1,
    target_trials_per_node=None,
    recruit_mode="n_participants",
    n_repeat_trials=0,
)

class Exp(psynet.experiment.Experiment):
    label = "Static experiment demo"
    initial_recruitment_size = 1

    timeline = Timeline(
        trial_maker,
    )

    def check_network_participants_relationship(self, participant):
        """
        This function checks that the network.participants relationship works correctly.
        The relationship works by retrieving all participants with trials in that network.
        We check this relationship by cross-referencing it against the participant.all_trials relationship.
        """
        participant_networks = set([trial.network for trial in participant.all_trials])
        all_networks = StaticNetwork.query.all()

        assert len(participant_networks) > 0

        counter = 0
        for network in all_networks:
            if participant in network.participants:
                assert network in participant_networks
                counter += 1
            else:
                assert network not in participant_networks

        assert counter == len(participant_networks)
