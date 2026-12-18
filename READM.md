# DGX Cursor Session Automation

## Overview

This repository contains a Python script that automates the deployment of a **Cursor session with one GPU** on the NVIDIA DGX cluster using **Ansible Automation Platform (AAP)**.

The script automates the process documented in the internal wiki: **Running Cursor on a DGX Compute Node**.

Once the session is created, the script returns an SSH command that the user can execute to connect to their GPU-enabled environment.

Automation based on these instructions:
[Running Cursor on a DGX Compute Node](https://albany.atlassian.net/wiki/spaces/askit/pages/2107572274/Running+Cursor+on+a+DGX+Compute+Node#4.-Create-authorized_keys-on-DGX)

## How It Works

1. User launches the automation through AAP.
2. The Python script creates a Cursor session on the DGX cluster.
3. One GPU is allocated to the session.
4. The script returns an SSH command for connecting to the session.

## Usage

1. Open Ansible Automation Platform (AAP).
2. Launch the corresponding job template.
3. Wait for the job to complete.
4. Copy the SSH command from the job output.
5. Run the command in your terminal to connect.

## Requirements

- Access to AAP.
- Authorized access to the DGX cluster.
- SSH client installed locally.

## Reference

Internal wiki: **Running Cursor on a DGX Compute Node**