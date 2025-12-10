# pylint: disable=unused-import,abstract-method

import logging
import random

from markupsafe import Markup

import psynet.experiment
from psynet.modular_page import KeyboardPushButtonControl, ModularPage, Prompt
from psynet.page import InfoPage
from psynet.timeline import join, switch, Timeline
from psynet.trial.static import StaticNetwork, StaticNode, StaticTrial, StaticTrialMaker

from . import node_creation, drum_machine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger()

def get_color_dict():
    return {'yellow': [60, 100, 50],
            'orange': [38.8, 100, 50],
            'green': [120, 100, 50],
            'blue': [240, 100, 50],
            'purple': [277, 87, 53],
            'pink': [349.5, 100, 87.6],
            'red': [0, 100, 50],
            'brown': [30, 100, 29],
            'grey': [0, 0, 50]}

class ColorTrial(StaticTrial):
    time_estimate = 3

    # todo: update this later, weighted situation
    # def finalize_definition(self, definition, experiment, participant):
    #     definition["feedback_color"] = random.choice(node_creation.COLORS)
    #     definition["director_matcher_color_match"] = (
    #             definition["feedback_color"] == definition.get("color")
    #     )
    #     return definition

    def finalize_definition(self, definition, experiment, participant):
        # Get all colors that have been shown in previous trials
        shown_colors = set()
        for trial in participant.all_trials:
            if hasattr(trial, 'definition') and 'color' in trial.definition:
                shown_colors.add(trial.definition['color'])

        # Get colors that haven't been shown yet
        available_colors = [c for c in node_creation.COLORS if c not in shown_colors]
        available_colors.append(definition.get("color"))
        #print(f'available colors: {available_colors}')

        # Choose randomly from available colors
        definition["feedback_color"] = random.choice(available_colors)
        definition["director_matcher_color_match"] = (
                definition["feedback_color"] == definition.get("color")
        )
        return definition

    def show_trial(self, experiment, participant):
        color = self.definition["color"]
        color_hsl = get_color_dict().get(color)

        return join(switch(
            "domino-choice",
            lambda participant: participant.current_trial.definition.get("domain"),
            branches={
                "communication":
                    ModularPage(
                        "director-task-communication",
                        Prompt(
                            Markup(
                                f"<div style='text-align:center;'>Create a rhythm to describe this color: {color}</div><br>"),                            text_align="center"),
                        drum_machine.ColorCubeControl(color_hsl, self.definition["drum_kit"], self.definition["grid_size"]),
                        time_estimate=self.time_estimate,
                        save_answer="last_action"
                    ),
                "music":
                    ModularPage(
                        "director-task-music",
                        Prompt(
                            Markup("<div style='text-align:center;'>Create an appealing rhythm.</div><br>"),
                            text_align="center"
                        ),
                        drum_machine.DrumMachineControl(self.definition["drum_kit"], self.definition["grid_size"]),
                        time_estimate=self.time_estimate,
                        save_answer="last_action"
                    ),
            }))

    def show_feedback(self, experiment, participant):

        return(join(switch(
            "four_switch",
            lambda participant: participant.current_trial.definition.get("domain"),
            branches={
                "music": switch(
                    "music",
                    lambda participant: participant.current_trial.definition.get("director_matcher_color_match"),
                    branches={
                        True: InfoPage("TODO", time_estimate=5),
                        False: InfoPage("TODO", time_estimate=5),
                    }
                ),
                "communication": switch(
                    "communication",
                    lambda participant: participant.current_trial.definition.get("director_matcher_color_match"),
                    branches={
                        True: InfoPage("Success! Your partner guessed the color you were referring to.", time_estimate=5),
                        False: InfoPage("Unsuccessful!  Your partner did not guess the color you were referring to.", time_estimate=5),
                    }
                ),
            }
        )))


class ColorTrialMaker(StaticTrialMaker):
    pass


trial_maker = ColorTrialMaker(
    id_="colors",
    trial_class=ColorTrial,
    nodes=node_creation.get_nodes,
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
