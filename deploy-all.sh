#!/bin/bash
set -e

cd infra/terraform
terraform apply -auto-approve

MASTER_IP=$(terraform output -raw master_public_ip)
WORKER_IPS=$(terraform output -json worker_public_ips)

WORKER1_IP=$(echo "$WORKER_IPS" | python3 -c "import sys,json; print(json.load(sys.stdin)[0])")
WORKER2_IP=$(echo "$WORKER_IPS" | python3 -c "import sys,json; print(json.load(sys.stdin)[1])")

echo "===== Cleaning old SSH keys ====="
ssh-keygen -R "$MASTER_IP" || true
ssh-keygen -R "$WORKER1_IP" || true
ssh-keygen -R "$WORKER2_IP" || true

cd ../ansible

cat > inventory.ini <<EOF
[k8s_master]
master ansible_host=$MASTER_IP ansible_user=ubuntu

[k8s_workers]
worker1 ansible_host=$WORKER1_IP ansible_user=ubuntu
worker2 ansible_host=$WORKER2_IP ansible_user=ubuntu

[k8s_cluster:children]
k8s_master
k8s_workers
EOF

echo "Inventory generated."

echo "===== Wait for SSH readiness ====="

for host in "$MASTER_IP" "$WORKER1_IP" "$WORKER2_IP"; do
  echo "Waiting for SSH on $host..."
  until ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 -i ~/.ssh/gcp_key ubuntu@$host "echo ready" >/dev/null 2>&1; do
    sleep 5
  done
  echo "$host is ready!"
done

echo "===== Test Ansible Connectivity ====="
ansible all -i inventory.ini -m ping --private-key ~/.ssh/gcp_key

echo "===== Run Full Ansible Deployment ====="
ansible-playbook -i inventory.ini site.yml --private-key ~/.ssh/gcp_key

echo "===== DEPLOYMENT COMPLETE ====="