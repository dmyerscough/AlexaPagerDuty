# -*- coding: utf-8 -*-

import logging
import os

import boto3
from ask_sdk_model.ui import Card
from botocore.exceptions import ClientError


def create_presigned_url(object_name):
    """Generate a presigned URL to share an S3 object with a capped expiration of 60 seconds

    :param object_name: string
    :return: Presigned URL as string. If error, returns None.
    """
    s3_client = boto3.client('s3',
                             region_name=os.environ.get('S3_PERSISTENCE_REGION'),
                             config=boto3.session.Config(signature_version='s3v4', s3={'addressing_style': 'path'}))
    try:
        bucket_name = os.environ.get('S3_PERSISTENCE_BUCKET')
        response = s3_client.generate_presigned_url('get_object',
                                                    Params={'Bucket': bucket_name,
                                                            'Key': object_name},
                                                    ExpiresIn=60*1)
    except ClientError as e:
        logging.error(e)
        return None

    # The response contains the presigned URL
    return response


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
