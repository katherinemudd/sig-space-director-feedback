# pylint: disable=unused-import,abstract-method

import logging
import random

from markupsafe import Markup

import psynet.experiment
from psynet.modular_page import KeyboardPushButtonControl, ModularPage, Prompt
from psynet.page import InfoPage
from psynet.timeline import join, switch, Timeline
from psynet.trial.static import StaticNetwork, StaticNode, StaticTrial, StaticTrialMaker
from sqlalchemy.orm import subqueryload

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
    EXP = 1  # value needs to be between 0 and 1, determines shape of probability function

    def finalize_definition(self, definition, experiment, participant):
        print(f'Round: {definition.get("repetition")}, trial number: {definition.get("position")}, {self.definition["color"]}')

        trial_number = definition.get("position")
        probability_of_success = 1 / ((10-trial_number) ** (self.EXP / definition.get("repetition")))

        definition["trial_number"] = trial_number
        definition["feedback_success"] = random.random() < probability_of_success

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
                                f"<div style='text-align:center;'>Create a rhythm to describe this color:</div><br>"), text_align="center"),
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
                    lambda participant: participant.current_trial.definition.get("feedback_success"),
                    branches={
                        True: InfoPage("TODO", time_estimate=5),
                        False: InfoPage("TODO", time_estimate=5),
                    }
                ),
                "communication": switch(
                    "communication",
                    lambda participant: participant.current_trial.definition.get("feedback_success"),
                    branches={
                        True: InfoPage(
                            Markup(
                                f'<p class="text-center">Success! Your partner guessed the color you were referring to: {self.definition["color"]},  trial n: {self.definition["trial_number"]}, rep n: {self.definition["repetition"]}.</p>'),
                            time_estimate=5
                        ),
                        False: InfoPage(
                            Markup(
                                f'<p class="text-center">Unsuccessful! Your partner did not guess the color you were referring to: {self.definition["color"]},  trial n: {self.definition["trial_number"]}, rep n: {self.definition["repetition"]}.</p>'),
                            time_estimate=5
                        ),
                    }
                ),
            }
        )))


class ColorTrialMaker(StaticTrialMaker):
    pass


class OrderedTrialMaker(StaticTrialMaker):
    def choose_block_order(self, experiment, participant, blocks):
        return ["rep_1", "rep_2", "rep_3"]


trial_maker = StaticTrialMaker(
    id_="color_experiment",
    trial_class=ColorTrial,
    nodes=node_creation.nodes,
    max_trials_per_participant=27,  # 9 colors × 3 repetitions
    expected_trials_per_participant=27,
    allow_repeated_nodes=False,
    balance_across_nodes=False,
    max_trials_per_block=9,  # All 9 colors per block
    choose_participant_group=lambda participant: random.choice(list(node_creation.conditions.keys())),
)


class Exp(psynet.experiment.Experiment):
    label = "Static experiment demo"
    initial_recruitment_size = 1

    timeline = Timeline(
        trial_maker,
    )

