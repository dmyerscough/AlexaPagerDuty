# -*- coding: utf-8 -*-

import pytest
from mock import patch
from pagerduty import PagerDuty


@patch("pagerduty.PagerDuty._request")
def test_get_user_details(mock_request):
    """
    Test returning the users details
    """
    expected_output = {"name": "Damian Myerscough"}
    mock_request.return_value = {"user": expected_output}

    pyger = PagerDuty("oauth-token")

    assert pyger._get_user_details() == expected_output
    mock_request.assert_called_once_with(endpoint='users/me')


@patch("pagerduty.PagerDuty._get_user_details")
def test_get_user_id(mock_user_details):
    """
    Test getting the users id
    """
    expected_output = 12345

    mock_user_details.return_value = {"user": "Damian Myerscough", "id": expected_output}

    pyger = PagerDuty("oauth-token")
    assert pyger._get_user_id() == expected_output


@patch("pagerduty.PagerDuty._request")
def test_whoami(mock_request):
    """
    Test getting the users name
    """
    expected_output = "Damian Myerscough"

    mock_request.return_value = {"user": {"name": expected_output}}

    pyger = PagerDuty("oauth-token")
    assert pyger.whoami() == expected_output
    mock_request.assert_called_once_with(endpoint='users/me')


@patch("pagerduty.PagerDuty._request")
@patch("pagerduty.PagerDuty._get_user_details")
def test_teams(mock_user_details, mock_request):
    """
    Test getting the users teams and team names
    """
    expected_output = {'My Team Name': 'PQ9K7I8'}

    mock_user_details.return_value = {
        "teams": [
            {
                "id": "PQ9K7I8",
                "type": "team_reference",
                "summary": "Engineering",
                "self": "https://api.pagerduty.com/teams/PQ9K7I8",
                "html_url": "https://subdomain.pagerduty.com/teams/PQ9K7I8"
            }
        ]
    }
    mock_request.return_value = {
        "team": {
            "name": "My Team Name"
        }
    }

    pyger = PagerDuty("oauth-token")

    assert pyger.teams() == expected_output

    mock_request.assert_called_once_with(endpoint="teams/PQ9K7I8")
    mock_user_details.assert_called()


@pytest.mark.skip(reason="Test needs to be written")
def test_oncall_next():
    pass


@pytest.mark.skip(reason="Test needs to be written")
def test_list_teams():
    pass


@pytest.mark.skip(reason="Test needs to be written")
def test_triggered_incidents():
    pass


@pytest.mark.skip(reason="Test needs to be written")
def test_acknowledge_incident():
    pass


@pytest.mark.skip(reason="Test needs to be written")
def test_acknowledge_incidents():
    pass
