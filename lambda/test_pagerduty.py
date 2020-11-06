# -*- coding: utf-8 -*-

from mock import patch
from pagerduty import PagerDuty


@patch("pagerduty.PagerDuty._request")
def test_get_user_details(mock_request):
    """

    """
    expected_output = {"name": "Damian Myerscough"}
    mock_request.return_value = {"user": expected_output}

    pyger = PagerDuty("oauth-token")

    assert pyger._get_user_details() == expected_output
    mock_request.assert_called_once_with(endpoint='users/me')


def test_get_user_id():
    """

    """
    pass


def test_whoami():
    """

    """
    pass


def test_team():
    pass


def test_teams():
    pass


def test_oncall_next():
    pass


def test_list_teams():
    pass


def test_triggered_incidents():
    pass


def test_acknowledge_incident():
    pass


def test_acknowledge_incidents():
    pass
