# -*- coding: utf-8 -*-

import concurrent.futures
import json
from datetime import datetime, timedelta
from typing import Any, Dict
from urllib.parse import urljoin

import requests
from constants import RESPONSE_STATUS_CODES
from exceptions import InvalidResponse
from retry import retry


class PagerDuty(object):

    PAGERDUTY_API_ENDPOINT = "https://api.pagerduty.com"
    PAGINATION_LIMIT = 100

    def __init__(self, oauth_token):
        self.oauth_token = oauth_token

    @retry(InvalidResponse, tries=3, jitter=(0, 3))
    def _request(self, endpoint, method="GET", headers=None, params=None, data=None):
        # type: (str, str, Any, Any) -> Dict
        """
        Query PagerDuty
        """
        _headers = {
            "Accept": "application/vnd.pagerduty+json;version=2",
            "Authorization": "Bearer " + self.oauth_token,
            "Content-Type": "application/json",
        }

        _params = {
            "limit": self.PAGINATION_LIMIT,
        }

        if data is None:
            data = {}

        req = requests.Session()

        if headers is not None:
            _headers.update(headers)

        if params:
            _params.update(params)

        resp = req.request(
            method=method,
            url=urljoin(self.PAGERDUTY_API_ENDPOINT, endpoint),
            data=data,
            params=_params,
            headers=_headers,
            timeout=5,
        )

        if resp.status_code != requests.codes.ok:
            raise InvalidResponse(RESPONSE_STATUS_CODES.get(resp.status_code, "I am unable to query PagerDuty at this time"))

        return resp.json()

    def _get_user_details(self):
        # type: () -> Dict
        """
        Return the users profile
        """
        return self._request(endpoint="users/me").get("user", {})

    def _get_user_id(self):
        # type: () -> str
        """
        Return the users ID
        """
        return self._get_user_details().get("id")

    def whoami(self):
        # type: () -> str
        """
        Query the users name
        """
        return self._request(endpoint="users/me").get("user", {}).get("name")

    def team(self, team_id):
        # type: (str) -> str
        """
        Return the team name
        """
        return self._request(endpoint=f"teams/{team_id}").get("team", {}).get("name")

    def teams(self):
        # type: () -> Dict
        """
        Return the list of teams the user is on
        """
        team_names = {}

        team_ids = [team_id["id"] for team_id in self._get_user_details().get("teams", [])]

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            query_team_names = {executor.submit(self.team, team_id): team_id for team_id in team_ids}

            for team in concurrent.futures.as_completed(query_team_names):
                team_names.update({team.result(): query_team_names[team]})

        return team_names

    def oncall_next(self):
        # type: () -> Dict
        """
        Return the users next oncall schedule

        TODO(damian): Look ahead more than three months
        """
        params = {
            "user_ids[]": self._get_user_id(),
            "until": (datetime.now() + timedelta(days=90)).strftime('%Y-%m-%d')  # Look forward three months from today
        }

        for oncall in self._request(endpoint="oncalls", params=params).get("oncalls"):
            if oncall.get("schedule") and oncall.get("start") and oncall.get("end"):
                summary = oncall.get("schedule").get("summary")

                oncall_start = datetime.strptime(oncall.get("start"), "%Y-%m-%dT%H:%M:%SZ").strftime("%A, %d %B, %Y")
                oncall_end = datetime.strptime(oncall.get("end"), "%Y-%m-%dT%H:%M:%SZ").strftime("%A, %d %B, %Y")

                return {"summary": summary, "start": oncall_start, "end": oncall_end}
        return {}

    def list_teams(self):
        # type: () -> Dict
        teams = {}

        resp = self._request(endpoint="/teams")

        teams.update({team["summary"]: team["id"] for team in resp.get("teams")})

        idx = 1
        while resp.get("more"):
            resp = self._request(endpoint="/teams", params={"offset": idx * self.PAGINATION_LIMIT})
            idx += 1

            teams.update({team["summary"]: team["id"] for team in resp.get("teams")})

        return teams

    def triggered_incidents(self):
        # type: () -> Dict
        """
        Return a dictionary of triggered incidents for the logged-in user
        """
        params = {"statuses[]": "triggered", "user_ids[]": self._get_user_id()}

        resp = self._request(endpoint="incidents", params=params)

        incidents = {incident["title"]: incident["id"] for incident in resp.get("incidents")}

        idx = 1  # Iterate over incidents in batches of 100
        while resp.get("more"):
            resp = self._request(endpoint="incidents", params=params.update({"offset": idx * self.PAGINATION_LIMIT}))
            idx += 1

            incidents.update({incident["title"]: incident["id"] for incident in resp.get("incidents")})

        return incidents

    def acknowledge_incident(self, incident_id):
        # type: (str) -> bool
        payload = {"incident": {"type": "incident_reference", "status": "acknowledged"}}

        _ = self._request(endpoint=f"incidents/{incident_id}", method="PUT", data=json.dumps(payload))

        return True

    def acknowledge_incidents(self):
        # type: () -> bool
        incidents = self.triggered_incidents()

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            acked = {executor.submit(self.acknowledge_incident, incident_id): incident_id for incident_id in incidents.keys()}

            # Check for errors to see if we could not ack an incident
            for incident in concurrent.futures.as_completed(acked):
                try:
                    _ = incident.result()
                except InvalidResponse:
                    return False
        return True
