# -*- coding: utf-8 -*-

import concurrent.futures
from datetime import datetime, timedelta
from typing import Any, Dict, List
from urllib.parse import urljoin

import requests
from constants import RESPONSE_STATUS_CODES


class PagerDuty(object):

    PAGERDUTY_API_ENDPOINT = "https://api.pagerduty.com"

    def __init__(self, oauth_token):
        self.oauth_token = oauth_token

    def _request(self, endpoint, method="GET", headers=None, params=None):
        # type: (str, str, Any, Any) -> Dict
        """
        Query PagerDuty
        """
        _headers = {
            "Accept": "application/vnd.pagerduty+json;version=2",
            "Authorization": "Bearer " + self.oauth_token,
        }

        _params = {}

        req = requests.Session()

        if headers is not None:
            _headers.update(headers)

        if params is not None:
            _params.update(params)

        resp = req.request(
            method=method,
            url=urljoin(self.PAGERDUTY_API_ENDPOINT, endpoint),
            params=_params,
            headers=_headers,
            timeout=5,
        )

        if resp.status_code != requests.codes.ok:
            return {"error": RESPONSE_STATUS_CODES.get(resp.status_code, "I am unable to query PagerDuty at this time")}

        return resp.json()

    def _has_errors(self, response):
        # type: () -> bool
        if "error" in response:
            return True
        return False

    def _get_user_details(self):
        # type: () -> Dict
        """
        Return the users profile
        """
        resp = self._request(endpoint="users/me")

        return resp.get("user", {}) if not self._has_errors(response=resp) else resp

    def _get_user_id(self):
        # type: () -> Dict
        """
        Return the users ID
        """
        resp = self._get_user_details()

        return resp.get("id") if not self._has_errors(response=resp) else resp

    def whoami(self):
        # type: () -> str
        """
        Query the users name
        """
        resp = self._request(endpoint="users/me")

        return resp.get("user", {}).get("name") if not self._has_errors(response=resp) else resp

    def team(self, team_id):
        # type: (str) -> str
        """
        Return the team name
        """
        resp = self._request(endpoint=f"teams/{team_id}")
        return resp.get("team", {}).get("name") if not self._has_errors(response=resp) else resp

    def teams(self):
        # type: () -> List
        """
        Return the list of teams the user is on
        """
        team_names = set()

        team_ids = [team_id["id"] for team_id in self._get_user_details().get("teams", [])]

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            query_team_names = {executor.submit(self.team, team_id): team_id for team_id in team_ids}

            # TODO(damian): Catch any exceptions thrown during the PagerDuty query
            for team in concurrent.futures.as_completed(query_team_names):
                team_names.add(team.result())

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

        oncall_schedule = self._request(endpoint="oncalls", params=params)

        if self._has_errors(oncall_schedule):
            return oncall_schedule

        for oncall in oncall_schedule.get("oncalls"):
            if oncall.get("schedule") and oncall.get("start") and oncall.get("end"):
                summary = oncall.get("schedule").get("summary")

                oncall_start = datetime.strptime(oncall.get("start"), "%Y-%m-%dT%H:%M:%SZ").strftime("%A, %d %B, %Y")
                oncall_end = datetime.strptime(oncall.get("end"), "%Y-%m-%dT%H:%M:%SZ").strftime("%A, %d %B, %Y")

                return {"summary": summary, "start": oncall_start, "end": oncall_end}
        return {}
