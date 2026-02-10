# TE-O11y-synch

A Python service for synchronizing users between ThousandEyes and Splunk Observability.

## Overview

This service runs in Kubernetes and automatically synchronizes users between a ThousandEyes instance and a Splunk Observability suite organization. It maintains a list of ThousandEyes admins in a local configuration file and adds/removes all other users in the Splunk O11y org as read-only users in ThousandEyes.

## Features

- Automated user synchronization between ThousandEyes and Splunk Observability
- Configurable admin user list
- Read-only user provisioning in ThousandEyes
- Kubernetes-ready deployment
- Scheduled sync operations

## Configuration

The service requires:
- ThousandEyes API credentials
- Splunk Observability API credentials
- Admin users configuration file

## Deployment

Designed to run as a containerized service in Kubernetes.

## Requirements

See `requirements.txt` for Python dependencies.
