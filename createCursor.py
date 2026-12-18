#!/usr/bin/env python3
"""
SSH automation script.

Flow:
  1. Prompt the user for a username + password.
  2. SSH into the remote server.
  3. Render TEMPLATE_ONE with the user's credentials, run it on the server,
     capture its output.
  4. Render TEMPLATE_TWO using that output, run it on the server, capture
     its output.
  5. Extract a command from the second script's output, run it locally.
  6. Detect the localhost port and open it in a browser.

Dependency:  pip install paramiko
"""

import getpass
import re
import shlex
import sys
import time
import os
import webbrowser
from dotenv import load_dotenv
import paramiko
from jinja2 import Environment, FileSystemLoader



cursor_sh = r"""
#!/bin/bash
#SBATCH --job-name=CURSOR_AUTOMATION
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --time=24:00:00
#SBATCH --mem=80G
#SBATCH --output=/network/rit/home/{{USERNAME}}/%x-%j.out
#SBATCH --error=/network/rit/home/{{USERNAME}}/%x-%j.err

ls /network/rit/dgx/{{FOLDER}}/

echo  $PWD
mkdir -p /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}

cd /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}

ssh-keygen -t rsa -b 4096 -f /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/ssh_host_rsa_key -N ''

chmod 600 /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/ssh_host_rsa_key

echo -e "ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBKVxkQkwWHHpIVX7Z+e1LbNgl1Ew2rKr73ZksN2PmNl35CdRvvIpyKJS0X3OM9zp7ea9bb5AD9Ewr+jrzhoj7I8= {{USERNAME}}@dgx-head01\nssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIHjKLKE66ys53DPfBXLc0TIoidWwoDeil453+xPJ1tnC {{USERNAME}}@container-host-p101.its.albany.edu\nssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQCY/8lNB3Usj7J1efYu3LMMmOLj/GtKx0iI7PvY0ReTqdYQo9NpRncMlE4CxT+lST/5vczMvwTDTZGpm0uHLcJUBg3gMb6x3n68cLnrjQWp28qok/vPTieNA4AuSz817MUY0xfTXDTIT2Zm/tgXLQ20Yg+Dd6Z4iaesrytTkC0GBku1i6WQGaZoug1uz8ghC+vbKNQWSxJsSoIEny7i31jjWJgNAPA4l1PNYjSoYbOUxfjIaV9FQFItpo98KIDbuO9q2bIrpGGXgu7aKVRzCdCozNR6rI1I8kmsRf7ECNGd4SlT8GrhSUZELLDxsOI4GAEpvPPLcgITtwYle5QIizmlJWpZ+J8XLGHdJ51JGHjkZorc5Ms8q1deqr3GyWdZTnj0e2lhdB31Q6k0N07I9zZp0M86Cqhu2AvlrUimz0JsOZSiL0bgRWkbyU7zny37wN4Wv8u6UKQGEH42auChjunPY8FDsaDB+Xi6JcGEDAWvT8cNwzZyzRV+bwC6XLCyvWU= {{USERNAME}}@dgx-head01" > /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/authorized_keys

chmod 600 /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/authorized_keys
ssh-keygen -lf /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/authorized_keys

echo -e "Port 9${SLURM_JOB_ID: -3}\nListenAddress 0.0.0.0\nHostKey /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/ssh_host_rsa_key\nAuthorizedKeysFile /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/authorized_keys\nStrictModes no\nPubkeyAuthentication yes\nPasswordAuthentication no\nKbdInteractiveAuthentication no\nPermitEmptyPasswords no\nUsePAM no\nAllowUsers {{USERNAME}}\nPrintMotd no\nPidFile /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/sshd.pid" > /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/sshd_config
echo "+++++++++++++++++++++++++++\n 9${SLURM_JOB_ID: -3} \n ++++++++++++++++++++++++++"

/usr/sbin/sshd -t -f /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/sshd_config

/usr/sbin/sshd -D -e -f /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/sshd_config 
echo "+++++++++++++++++++++++++++++++++\n 9${SLURM_JOB_ID: -3} \n +++++++++++++++++++"

"""

load_dotenv()
USERNAME = os.getenv('username')
PASSWORD = os.getenv('password')
FOLDER = os.getenv('folder')

DEBUG = True

# ---------------------------------------------------------------------
# CONFIGURATION  ---  EDIT THIS SECTION TO MATCH YOUR ENVIRONMENT
# ---------------------------------------------------------------------

SSH_HOST = "dgx-head01.its.albany.edu"
SSH_PORT = 22
BACKEND_JOB_NAME = "Ollama"
OPENCLAW_JOB_NAME = "OpenClaw"
# ---------------------------------------------------------------------
# IMPLEMENTATION
# ---------------------------------------------------------------------

def get_credentials():
    if re.DEBUG:
        return USERNAME, PASSWORD, FOLDER
    else:
        username = input("Username: ").strip()
        password = getpass.getpass("Password: ")
        folder = input("Folder (optional): ").strip()
        if folder == "":
            folder = f"dgx_aiworkshop_lab/{username}"
        if not username or not password:
            sys.exit("Username and password are required.")
        return username, password, folder


def ssh_connect(host, port, username, password, sock=None):
    try:
        print(f"Connecting to {host}:{port} as {username}...")
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(
                    host, port=port, username=username, password=password, sock=sock,    
            look_for_keys=False, allow_agent=False,
        )
        return client
    except Exception as e:
        print(f"SSH connection failed: {e}")
        input("Press Enter to exit...")
    

def run_remote_script1(client, script_text, label):
    """Upload script_text to /tmp on the server, execute it, return stdout."""
    username =client.get_transport().get_username()
    remote_path = f"auto_{label}_{int(time.time())}.sh"
    sftp = client.open_sftp()

    # Check if there is a model running? If so, kill it before starting a new one.
    _, stdout, stderr = client.exec_command(f"bash -lc 'squeue -u {username} | grep {BACKEND_JOB_NAME}'")
    print(f"Checking for existing {BACKEND_JOB_NAME} jobs...")
    commandOutput= stdout.read().decode("utf-8", errors="replace")
    print(f"squeue output:\n{commandOutput}")
    jobIDs = re.findall(r'^\s*(\d+)', commandOutput, re.MULTILINE)
    if jobIDs:
        print(f"Found existing jobs for {BACKEND_JOB_NAME}: {', '.join(jobIDs)}. Cancelling them...")
        for job in jobIDs:
            _, stdout, stderr = client.exec_command(f"bash -lc 'scancel {job}'")
            print(f"Cancelled existing job {job} for {BACKEND_JOB_NAME}.")
            print(f"Cancelled job outpu: \n {stdout.read().decode('utf-8', errors='replace')}")
        print("Cancelled all existing jobs...")
    print("Starting New Job...")

    # create a new job for the backend, and capture its output to get the host:port.
    try:
        with sftp.file(remote_path, "w") as f:
            f.write(script_text)
    finally:
        sftp.close()        
    
    # kick the job off with sbatch, capture the job ID, then poll for the .out file to get the output
    print(f"[remote] running {label}...")
    _, stdout, stderr = client.exec_command(f"bash -lc 'sbatch ~/{remote_path}'")
    out0 = stdout.read().decode("utf-8", errors="replace")
    err0 = stderr.read().decode("utf-8", errors="replace")
    jobID = out0.split(' ')[-1].strip() + '.out'
    print(f"Submitted job {jobID} for {label}.")

    url = None
    
    # check out file for url.
    while not url:
        _, stdout, stderr = client.exec_command(f"cat {jobID} | grep http")
        out0 = stdout.read().decode("utf-8", errors="replace")
        err0 = stderr.read().decode("utf-8", errors="replace")
        m = re.search(r"https?://([^:/\s]+):(\d+)", out0)
        if m:
            host, port = m.group(1), int(m.group(2))
            url = f"http://{host}:{port}"
        if "Failed to invoke spank plugin stack" in out0 or "container start failed with error code: 1" in out0:
            print(f"Job {jobID} failed to start. Check the job output for details.")
            input("Press Enter to exit...")
            sys.exit(1)
        time.sleep(1)
        print(f"Waiting for {label} output... {jobID}")
    return url



# def run_remote_script2(client, script_text, label):
#     """Upload script_text to /tmp on the server, execute it, return stdout."""
#     username =client.get_transport().get_username()
#     remote_path = f"auto_{label}_{int(time.time())}.sh"
#     sftp = client.open_sftp()

#     # Check if there is a model running? If so, kill it before starting a new one.
#     _, stdout, stderr = client.exec_command(f"bash -lc 'squeue -u {username} | grep {OPENCLAW_JOB_NAME}'")
#     print(f"Checking for existing {OPENCLAW_JOB_NAME} jobs...")
#     commandOutput= stdout.read().decode("utf-8", errors="replace")
#     print(f"squeue output:\n{commandOutput}")
#     jobIDs = re.findall(r'^\s*(\d+)', commandOutput, re.MULTILINE)
#     if jobIDs:
#         print(f"Found existing jobs for {OPENCLAW_JOB_NAME}: {', '.join(jobIDs)}. Cancelling them...")
#         for job in jobIDs:
#             _, stdout, stderr = client.exec_command(f"bash -lc 'scancel {job}'")
#             print(f"Cancelled existing job {job} for {OPENCLAW_JOB_NAME}.")
#             print(f"Cancelled job output: {stdout.read().decode('utf-8', errors='replace')}")
#         print("Cancelled all existing jobs...")
#     print("Starting New Job...")
    
#     # create a new job for the frontend, and capture its output to get the host:port.

#     try:
#         with sftp.file(remote_path, "w") as f:
#             f.write(script_text)
#     finally:
#         sftp.close()

#     print(f"[remote] running {label}...")
#     _, stdout, stderr = client.exec_command(f"bash -lc 'sbatch ~/{remote_path}'")
#     out0 = stdout.read().decode("utf-8", errors="replace")
#     err0 = stderr.read().decode("utf-8", errors="replace")    
#     jobID = out0.split(' ')[-1].strip() + '.out'
#     print(f"Submitted job {jobID} for {label}.")
#     command = None

    
#     # check out file for command.
#     while not command:
#         _, stdout, stderr = client.exec_command(f"cat {jobID} | grep ssh")
#         out0 = stdout.read().decode("utf-8", errors="replace")
#         err0 = stderr.read().decode("utf-8", errors="replace")
#         if len(out0.strip().split('\n')) < 2 :
#             time.sleep(1)
#             print(f"Waiting for {label} output... {jobID}")
#         else:
#             command = out0.strip().split('\n')[-1].strip()
#     _, stdout, stderr = client.exec_command(f"rm ~/{remote_path}")
#     finished = True
#     while not finished:
#         _, stdout, stderr = client.exec_command(f"cat {jobID}")
#         if "FINAL STATUS" in stdout.read().decode("utf-8", errors="replace"):
#             finished = True
#         elif "Gateway process died" in stdout.read().decode("utf-8", errors="replace"):
#             print(f"Job output:\n\n{stdout.read().decode('utf-8', errors='replace')}")
#             print(f"Job {jobID} failed to start. Check the job output for details.")
#             input("Press Enter to exit...")
#             sys.exit(1)
#         else:
#             print(f"Waiting for {label} to finish launching gateway... {jobID}")
#             time.sleep(1)
#     return command



def run_local_and_open_browser(command, username=None, password=None):
    tokens = shlex.split(command)

    SSH_USER = username
    SSH_PASSWORD = password
    REMOTE_HOST = tokens[-2].split('@')[-1].split(':')[1]
    # tokens[tokens.index('-J') + 1].split('@')[1].split(':')[0]
    SSH_PORT = 22
    OC_HOST = tokens[-1].split('@')[-1].split(':')[0]
    target_port = 22
    local_bind_host = 'localhost'
    LOCAL_PORT =  int(tokens[tokens.index('-L') + 1].split(':')[0])
    REMOTE_PORT = int(tokens[tokens.index('-L') + 1].split(':')[2])
    remote_bind_host = 'localhost'
    server = None
    jump_client = None
    target_client = None
    from sshTunnel import ForwardHandler, ForwardServer
    
    client = paramiko.SSHClient()
    client.load_system_host_keys()
    # Use AutoAddPolicy only if you accept the risk on first connect
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    client.connect(
        hostname=OC_HOST,
        port=SSH_PORT,
        username=SSH_USER,
        password=SSH_PASSWORD,
        allow_agent=True,
        look_for_keys=True,
    )

    transport = client.get_transport()
    transport.set_keepalive(30)

    server = ForwardServer(("127.0.0.1", LOCAL_PORT), ForwardHandler)
    server.ssh_transport = transport
    server.remote_host = REMOTE_HOST
    server.remote_port = REMOTE_PORT

    print(f"Running OpenClaw at: 127.0.0.1:{LOCAL_PORT}/chat?token=1234 "
          f"via {SSH_USER}@{OC_HOST}  (Ctrl+C to stop)")
    
    try:
        url = "http://" + local_bind_host + ":" + str(LOCAL_PORT)+"/chat?token=1234"
        print(webbrowser.open_new(url=url))
        server.serve_forever()       # this is the equivalent of `-N`
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        client.close()

def main():
    disclaimer = """
    Disclaimer: It is a very bad idea to run unsigned executables, 
    and especially to enter your credentials into them. These 
    instructions describe an extremely temporary workflow written 
    specifically for this workshop. The executable will not function 
    after the workshop ends and should be deleted immediately 
    thereafter. 
    A more stable workflow (and relevant documentation) is currently being developed."""
    input(f"{disclaimer}\n\nPress Enter to acknowledge and continue...\n")
    
    username = os.getenv('USERNAME')
    password = os.getenv('PASSWORD')
    folder = os.getenv('folder')
    if not username or not password:
        username, password, folder = get_credentials()
    if not folder:
        folder = f"dgx_aiworkshop_lab/{username}"

    client = ssh_connect(SSH_HOST, SSH_PORT, username, password)
    try:
        environment = Environment()
        backendTemplate = environment.from_string(cursor_sh)
        script_one = backendTemplate.render(DGX_FOLDER_NAME=folder, JOB_NAME = BACKEND_JOB_NAME)
        out_one = run_remote_script1(client, script_one, "stage1")
        print(f"--- stage1 output ---\n{out_one}\n---------------------\n")

       

    finally:
        client.close()
    command = f'ssh {username}@dgx-head01.its.albany.edu'
    run_local_and_open_browser(command, username, password)

if __name__ == "__main__":
    main()