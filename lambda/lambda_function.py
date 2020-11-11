# -*- coding: utf-8 -*-

import logging

import ask_sdk_core.utils as ask_utils
from ask_sdk_core.dispatch_components import (AbstractExceptionHandler,
                                              AbstractRequestHandler)
from ask_sdk_core.handler_input import HandlerInput
from ask_sdk_core.skill_builder import SkillBuilder
from ask_sdk_model import Response
from ask_sdk_model.ui import Card
from exceptions import InvalidResponse
from pagerduty import PagerDuty

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def require_linking(handler_input):
    """
    Check to see if the user has authenticated against PagerDuty
    """
    return handler_input.response_builder.speak(
        "To start using this skill, please visit the home section of the Alexa app and click on the link to connect with the Alexa"
    ).set_card(Card("LinkAccount")).set_should_end_session(True).response


class LaunchRequestHandler(AbstractRequestHandler):
    """Handler for Skill Launch."""
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_request_type("LaunchRequest")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        speak_output = "Welcome to PagerDuty, you can say help for a list of commands"

        if handler_input.request_envelope.context.system.user.access_token is None:
            return require_linking(handler_input)

        return handler_input.response_builder.speak(speak_output).ask(speak_output).response


class WhoAmIIntentHandler(AbstractRequestHandler):
    """
    Return the user who is logged in
    """
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_intent_name("WhoAmIIntent")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        if handler_input.request_envelope.context.system.user.access_token is None:
            return require_linking(handler_input)

        pyduty = PagerDuty(handler_input.request_envelope.context.system.user.access_token)

        try:
            speak_output = pyduty.whoami()
        except InvalidResponse as err:
            speak_output = err

        return handler_input.response_builder.speak(speak_output).response


class WhatTeamsAmIOnHandler(AbstractRequestHandler):
    """
    List all the teams you are apart of
    """
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_intent_name("WhatTeamsAmIOnIntent")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        if handler_input.request_envelope.context.system.user.access_token is None:
            return require_linking(handler_input)

        pyduty = PagerDuty(handler_input.request_envelope.context.system.user.access_token)

        try:
            teams = pyduty.teams()
        except InvalidResponse as err:
            return handler_input.response_builder.speak(err).response

        team_names = []

        if len(teams) == 0:
            speak_output = "You are not assigned to any teams"
        else:
            speak_output = "You are part of the "

        for team_name in teams.keys():
            team_names.append(team_name)

        speak_output += ", ".join(team_names) + (" teams" if len(teams) > 1 else " team")

        return handler_input.response_builder.speak(speak_output).response


class WhenAmIOncallNextHandler(AbstractRequestHandler):
    """
    Get when the next user is oncall (Ignoring schedules where you are permanently oncall)
    """
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_intent_name("WhenAmIOncallNextIntent")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        if handler_input.request_envelope.context.system.user.access_token is None:
            return require_linking(handler_input)

        pyduty = PagerDuty(handler_input.request_envelope.context.system.user.access_token)

        try:
            oncall = pyduty.oncall_next()
        except InvalidResponse as err:
            return handler_input.response_builder.speak(err).response

        if not oncall:
            return handler_input.response_builder.speak("I cannot find your next on-call schedule").response

        return handler_input.response_builder.speak(
            f"You are next oncall for {oncall['summary']} on {oncall['start']} until {oncall['end']}"
        ).response


class AcknowledgeAllIncidentsIntentHandler(AbstractRequestHandler):
    """
    Acknowledge all incidents assigned to the user
    """
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_intent_name("AcknowledgeAllIncidentsIntent")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        if handler_input.request_envelope.context.system.user.access_token is None:
            return require_linking(handler_input)

        pyduty = PagerDuty(handler_input.request_envelope.context.system.user.access_token)

        try:
            acknowledged = pyduty.acknowledge_incidents()
        except InvalidResponse as err:
            return handler_input.response_builder.speak(err).response

        if acknowledged:
            speak_output = "I have acknowledged all incidents assigned to you"
        else:
            speak_output = "I was unable to acknowledge all incidents assigned to you"

        return handler_input.response_builder.speak(speak_output).response


class ListAllIncidentsIntentHandler(AbstractRequestHandler):
    """
    List all incidents assigned to the user
    """
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_intent_name("ListAllIncidentsIntent")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        if handler_input.request_envelope.context.system.user.access_token is None:
            return require_linking(handler_input)

        pyduty = PagerDuty(handler_input.request_envelope.context.system.user.access_token)

        try:
            incidents = pyduty.triggered_incidents()
        except InvalidResponse as err:
            return handler_input.response_builder.speak(err).response

        if incidents:
            speak_output = "You have " + ", ".join(incidents.keys()) + " assigned to you"
        else:
            speak_output = "You do not have any incidents assigned to you."

        return handler_input.response_builder.speak(speak_output).response


class HelpIntentHandler(AbstractRequestHandler):
    """Handler for Help Intent."""
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_intent_name("AMAZON.HelpIntent")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        intents = [
            "Who am I?",
            "When am I next on-call?",
            "What teams am I on?",
            "Acknowledge all alerts",
            "What are my open alerts?"
        ]
        speak_output = "You can say: " + ", ".join(intents)

        return handler_input.response_builder.speak(speak_output).ask(speak_output).response


class CancelOrStopIntentHandler(AbstractRequestHandler):
    """Single handler for Cancel and Stop Intent."""
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return (ask_utils.is_intent_name("AMAZON.CancelIntent")(handler_input) or
                ask_utils.is_intent_name("AMAZON.StopIntent")(handler_input))

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        speak_output = "Goodbye!"

        return handler_input.response_builder.speak(speak_output).response


class SessionEndedRequestHandler(AbstractRequestHandler):
    """Handler for Session End."""
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_request_type("SessionEndedRequest")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response

        # Any cleanup logic goes here.
        return handler_input.response_builder.response


class IntentReflectorHandler(AbstractRequestHandler):
    """The intent reflector is used for interaction model testing and debugging.
    It will simply repeat the intent the user said. You can create custom handlers
    for your intents by defining them above, then also adding them to the request
    handler chain below.
    """
    def can_handle(self, handler_input):
        # type: (HandlerInput) -> bool
        return ask_utils.is_request_type("IntentRequest")(handler_input)

    def handle(self, handler_input):
        # type: (HandlerInput) -> Response
        intent_name = ask_utils.get_intent_name(handler_input)
        speak_output = "You just triggered " + intent_name + "."

        return handler_input.response_builder.speak(speak_output).response


class CatchAllExceptionHandler(AbstractExceptionHandler):
    """Generic error handling to capture any syntax or routing errors. If you receive an error
    stating the request handler chain is not found, you have not implemented a handler for
    the intent being invoked or included it in the skill builder below.
    """
    def can_handle(self, handler_input, exception):
        # type: (HandlerInput, Exception) -> bool
        return True

    def handle(self, handler_input, exception):
        # type: (HandlerInput, Exception) -> Response
        logger.error(exception, exc_info=True)

        speak_output = "Sorry, I had trouble doing what you asked. Please try again."

        return handler_input.response_builder.speak(speak_output).ask(speak_output).response

# The SkillBuilder object acts as the entry point for your skill, routing all request and response
# payloads to the handlers above. Make sure any new handlers or interceptors you've
# defined are included below. The order matters - they're processed top to bottom.


sb = SkillBuilder()

sb.add_request_handler(LaunchRequestHandler())
sb.add_request_handler(WhoAmIIntentHandler())

sb.add_request_handler(WhatTeamsAmIOnHandler())
sb.add_request_handler(WhenAmIOncallNextHandler())

sb.add_request_handler(AcknowledgeAllIncidentsIntentHandler())
sb.add_request_handler(ListAllIncidentsIntentHandler())

sb.add_request_handler(HelpIntentHandler())
sb.add_request_handler(CancelOrStopIntentHandler())
sb.add_request_handler(SessionEndedRequestHandler())
sb.add_request_handler(IntentReflectorHandler())  # make sure IntentReflectorHandler is last so it doesn't override your custom intent handlers

sb.add_exception_handler(CatchAllExceptionHandler())

lambda_handler = sb.lambda_handler()
