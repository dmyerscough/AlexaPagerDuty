# -*- coding: utf-8 -*-

from ask_sdk_model.ui import Card


def auth_required(func):
    def wrapper(self, handler_input):
        if handler_input.request_envelope.context.system.user.access_token is None:
            return require_linking(handler_input)
        return func(self, handler_input)
    return wrapper


def require_linking(handler_input):
    """
    Check to see if the user has authenticated against PagerDuty
    """
    return handler_input.response_builder.speak(
        "To start using this skill, please visit the home section of the Alexa app and click on the link to connect with the Alexa"
    ).set_card(Card("LinkAccount")).set_should_end_session(True).response
