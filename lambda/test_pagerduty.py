# -*- coding: utf-8 -*-

from freezegun import freeze_time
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


@patch("pagerduty.PagerDuty._get_user_id")
@patch("pagerduty.PagerDuty._request")
def test_oncall_next(mock_request, mock_get_user_id):
    """
    Test checking your next on-call schedule
    """
    mock_request.return_value = {
        "oncalls": [
            {
                "user": {
                    "id": "PT23IWX",
                    "type": "user_reference",
                    "summary": "Damian Myerscough",
                    "self": "https://api.pagerduty.com/users/PT23IWX",
                    "html_url": "https://subdomain.pagerduty.com/users/PT23IWX"
                },
                "schedule": {
                    "id": "PI7DH85",
                    "type": "schedule_reference",
                    "summary": "Daily Engineering Rotation",
                    "self": "https://api.pagerduty.com/schedules/PI7DH85",
                    "html_url": "https://subdomain.pagerduty.com/schedules/PI7DH85"
                },
                "escalation_policy": {
                    "id": "PT20YPA",
                    "type": "escalation_policy_reference",
                    "summary": "Engineering Escalation Policy",
                    "self": "https://api.pagerduty.com/escalation_policies/PT20YPA",
                    "html_url": "https://subdomain.pagerduty.com/escalation_policies/PT20YPA"
                },
                "escalation_level": 2,
                "start": "2015-03-06T15:28:51-05:00",
                "end": "2015-03-07T15:28:51-05:00"
            }
        ]
    }
    mock_get_user_id.return_value = "PT23IWX"

    pyger = PagerDuty("oauth-token")

    with freeze_time("2015-03-06"):
        assert pyger.oncall_next() == {
            "summary": "Daily Engineering Rotation",
            "start": "Friday, 06 March, 2015",
            "end": "Saturday, 07 March, 2015"
        }

    mock_request.assert_called_once_with(endpoint='oncalls', params={'user_ids[]': 'PT23IWX', 'until': '2015-06-04'})


@patch("pagerduty.PagerDuty._request")
def test_list_teams(mock_request):
    """
    Test listing all teams
    """
    mock_request.return_value = {
        "teams": [
            {
                "id": "PQ9K7I8",
                "type": "team",
                "summary": "Engineering",
                "self": "https://api.pagerduty.com/teams/PQ9K7I8",
                "html_url": "https://subdomain.pagerduty.com/teams/PQ9K7I8",
                "name": "Engineering",
                "description": "All engineering"
            }
        ],
        "limit": 100,
        "offset": 0,
        "more": False,
        "total": "null"
    }

    pyger = PagerDuty("oauth-token")

    assert pyger.list_teams() == {"Engineering": "PQ9K7I8"}
    mock_request.assert_called_once_with(endpoint="/teams")


@patch("pagerduty.PagerDuty._request")
@patch("pagerduty.PagerDuty._get_user_id")
def test_triggered_incidents(mock_get_user_id, mock_request):
    """
    Test getting a list of triggered incidents
    """
    mock_get_user_id.return_value = "12345"
    mock_request.return_value = {
        "incidents": [
            {
                "id": "PT4KHLK",
                "type": "incident",
                "summary": "[#1234] The server is on fire.",
                "self": "https://api.pagerduty.com/incidents/PT4KHLK",
                "html_url": "https://subdomain.pagerduty.com/incidents/PT4KHLK",
                "incident_number": 1234,
                "created_at": "2015-10-06T21:30:42Z",
                "status": "triggered",
                "title": "The server is on fire.",
                "incident_key": "baf7cf21b1da41b4b0221008339ff357",
                "service": {
                    "id": "PIJ90N7",
                    "type": "service_reference",
                    "summary": "My Mail Service",
                    "self": "https://api.pagerduty.com/services/PIJ90N7",
                    "html_url": "https://subdomain.pagerduty.com/services/PIJ90N7"
                },
                "priority": {
                    "id": "P53ZZH5",
                    "type": "priority_reference",
                    "summary": "P2",
                    "self": "https://api.pagerduty.com/priorities/P53ZZH5"
                },
                "assigned_via": "escalation_policy",
                "assignments": [],
                "acknowledgements": [],
                "last_status_change_at": "2015-10-06T21:38:23Z",
                "last_status_change_by": {},
                "first_trigger_log_entry": {},
                "escalation_policy": {},
                "teams": [
                    {
                        "id": "PQ9K7I8",
                        "type": "team_reference",
                        "summary": "Engineering",
                        "self": "https://api.pagerduty.com/teams/PQ9K7I8",
                        "html_url": "https://subdomain.pagerduty.com/teams/PQ9K7I8"
                    }
                ],
                "urgency": "high",
                "conference_bridge": {
                    "conference_number": "+1-415-555-1212,,,,1234#",
                    "conference_url": "https://example.com/acb-123"
                }
            }
        ],
        "limit": 1,
        "offset": 0,
        "more": False
    }

    pyger = PagerDuty("oauth-token")

    assert pyger.triggered_incidents() == {"The server is on fire.": "PT4KHLK"}
    assert mock_get_user_id.called

    mock_request.assert_called_once_with(endpoint='incidents', params={'statuses[]': 'triggered', 'user_ids[]': '12345'})


@patch("pagerduty.PagerDuty.triggered_incidents")
@patch("pagerduty.PagerDuty.acknowledge_incident")
def test_acknowledge_incidents(mock_acknowledge_incident, mock_triggered_incidents):
    """
    Test acknowledging all triggered incidents
    """
    mock_triggered_incidents.return_value = {"The server is on fire.": "PT4KHLK"}

    pyger = PagerDuty("oauth-token")

    assert pyger.acknowledge_incidents()
    assert mock_triggered_incidents.called

    mock_acknowledge_incident.assert_called_once_with("PT4KHLK")
