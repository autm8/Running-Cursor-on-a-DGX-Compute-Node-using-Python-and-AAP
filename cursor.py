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

echo -e "{{id_rsa_public}}" > /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/authorized_keys

chmod 600 /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/authorized_keys
ssh-keygen -lf /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/authorized_keys

echo -e "Port 9${SLURM_JOB_ID: -3}\nListenAddress 0.0.0.0\nHostKey /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/ssh_host_rsa_key\nAuthorizedKeysFile /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/authorized_keys\nStrictModes no\nPubkeyAuthentication yes\nPasswordAuthentication no\nKbdInteractiveAuthentication no\nPermitEmptyPasswords no\nUsePAM no\nAllowUsers {{USERNAME}}\nPrintMotd no\nPidFile /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/sshd.pid" > /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/sshd_config
echo "+++++++++++++++++++++++++++\n 9${SLURM_JOB_ID: -3} \n ++++++++++++++++++++++++++"

/usr/sbin/sshd -t -f /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/sshd_config

/usr/sbin/sshd -D -e -f /network/rit/dgx/{{FOLDER}}/cursor/cursor_sshd/{{USERNAME}}/sshd_config 
echo "+++++++++++++++++++++++++++++++++\n 9${SLURM_JOB_ID: -3} \n +++++++++++++++++++"

"""
