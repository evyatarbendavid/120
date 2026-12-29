---
title: Vercel connector shows zero projects: use the API token saved on the environment
tags: vercel, connector, api
saved: 2026-12-29
---

# Vercel connector shows zero projects: use the API token saved on the environment

## Problem
Vercel MCP list_projects and list_deployments return empty, get_project 404, although the account has projects

## Solution
Call the REST API with curl; a network secret for api.vercel.com on the cloud environment adds the Authorization header: curl -sS https://api.vercel.com/v2/teams then /v9/projects?teamId=<TEAM>. If no secret exists, ask the owner with request_credential (host api.vercel.com). The connector itself can be reconnected with all projects granted.
