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