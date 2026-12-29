#!/usr/bin/env python3
"""Generate aggregate profile stats, including private data with an owner token."""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import json
import os
import re
import urllib.request
import urllib.error
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]
QUERY = """query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""
COLORS = {"TypeScript":"#3178c6", "JavaScript":"#f1e05a", "Python":"#3572A5",
          "C++":"#f34b7d", "HTML":"#e34c26", "CSS":"#563d7c", "Dart":"#00b4ab",
          "Java":"#b07219", "Go":"#00add8", "Rust":"#dea584", "Shell":"#89e051",
          "Kotlin":"#a97bff", "Swift":"#f05138", "C":"#555555", "Other":"#907d6c"}

def request(url, token=None, body=None):
    headers = {"User-Agent": "mdtalhadev1-profile", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if body is not None:
        headers["Content-Type"] = "application/json"
    with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=headers), timeout=45) as response:
        return response.read(), response.headers

def rest(url, token):
